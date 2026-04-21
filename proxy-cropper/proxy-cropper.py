#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

import gi
gi.require_version('Gimp', '3.0')
from gi.repository import Gimp
gi.require_version('GimpUi', '3.0')
from gi.repository import GimpUi
from gi.repository import GLib
from gi.repository import Gio

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk


def compute_crop(width, height):
    # Empirical formula from print-proxy-prep; estimates DPI then takes 12% as bleed
    return round(0.12 * min(width / 2.72, height / 3.7))


def choose_folder(parent, title):
    dialog = Gtk.FileChooserDialog(
        title=title,
        parent=parent,
        action=Gtk.FileChooserAction.SELECT_FOLDER)
    dialog.add_button("_Cancel", Gtk.ResponseType.CANCEL)
    dialog.add_button("_Select", Gtk.ResponseType.OK)
    dialog.set_modal(True)

    response = dialog.run()
    path = dialog.get_filename() if response == Gtk.ResponseType.OK else None
    dialog.destroy()
    return path


def process_image(image, output_path, corner_pct):
    width = image.get_width()
    height = image.get_height()
    crop = compute_crop(width, height)

    new_w = width - 2 * crop
    new_h = height - 2 * crop
    if new_w <= 0 or new_h <= 0:
        return False

    image.crop(new_w, new_h, crop, crop)

    layer = image.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
    if not layer.has_alpha():
        layer.add_alpha()

    # Matches GIMP's Select > Rounded Rectangle, which uses half the short side
    radius = (corner_pct / 100.0) * min(new_w, new_h) / 2

    # Select the rounded rect, invert to get the corners, clear them to transparent
    image.select_round_rectangle(
        Gimp.ChannelOps.REPLACE,
        0, 0, new_w, new_h,
        radius, radius)
    Gimp.Selection.invert(image)
    layer.edit_clear()
    Gimp.Selection.none(image)

    out_file = Gio.File.new_for_path(output_path)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, image, out_file, None)
    return True


def run_current_image(procedure, run_mode, image, drawables, config, run_data):
    GimpUi.init("proxy-cropper")

    dialog = GimpUi.Dialog(title="Proxy Cropper", role="proxy-cropper")
    dialog.add_button("_Cancel", Gtk.ResponseType.CANCEL)
    dialog.add_button("_OK", Gtk.ResponseType.OK)

    box = dialog.get_content_area()

    grid = Gtk.Grid()
    grid.set_column_spacing(12)
    grid.set_row_spacing(8)
    grid.set_border_width(12)

    corner_spin = Gtk.SpinButton.new_with_range(0.0, 50.0, 1.0)
    corner_spin.set_value(9.0)
    corner_spin.set_digits(1)
    grid.attach(Gtk.Label(label="Corner radius %:", xalign=0), 0, 0, 1, 1)
    grid.attach(corner_spin, 1, 0, 1, 1)

    out_btn = Gtk.Button(label="(none selected)")
    out_path = [None]

    def on_out_clicked(btn):
        path = choose_folder(dialog, "Select output folder")
        if path:
            out_path[0] = path
            btn.set_label(os.path.basename(path))

    out_btn.connect("clicked", on_out_clicked)
    grid.attach(Gtk.Label(label="Output folder:", xalign=0), 0, 1, 1, 1)
    grid.attach(out_btn, 1, 1, 1, 1)

    box.pack_start(grid, True, True, 0)
    dialog.show_all()

    if dialog.run() != Gtk.ResponseType.OK:
        dialog.destroy()
        return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())

    corner_pct = corner_spin.get_value()
    output_folder = out_path[0]
    dialog.destroy()

    if not output_folder:
        Gimp.message("No output folder selected.")
        return procedure.new_return_values(
            Gimp.PDBStatusType.EXECUTION_ERROR, GLib.Error())

    image.undo_group_start()

    file_info = image.get_file()
    base = os.path.splitext(file_info.get_basename())[0] if file_info else "untitled"
    output_path = os.path.join(output_folder, base + ".png")

    success = process_image(image, output_path, corner_pct)

    image.undo_group_end()

    if not success:
        Gimp.message("Image too small to crop.")
        return procedure.new_return_values(
            Gimp.PDBStatusType.EXECUTION_ERROR, GLib.Error())

    Gimp.displays_flush()
    Gimp.message(f"Saved: {output_path}")
    return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())


def run_batch(procedure, run_mode, image, drawables, config, run_data):
    GimpUi.init("proxy-cropper")

    dialog = GimpUi.Dialog(
        title="Proxy Cropper — Batch", role="proxy-cropper-batch")
    dialog.add_button("_Cancel", Gtk.ResponseType.CANCEL)
    dialog.add_button("_OK", Gtk.ResponseType.OK)

    box = dialog.get_content_area()

    grid = Gtk.Grid()
    grid.set_column_spacing(12)
    grid.set_row_spacing(8)
    grid.set_border_width(12)

    corner_spin = Gtk.SpinButton.new_with_range(0.0, 50.0, 1.0)
    corner_spin.set_value(9.0)
    corner_spin.set_digits(1)
    grid.attach(Gtk.Label(label="Corner radius %:", xalign=0), 0, 0, 1, 1)
    grid.attach(corner_spin, 1, 0, 1, 1)

    in_btn = Gtk.Button(label="(none selected)")
    in_path = [None]

    def on_in_clicked(btn):
        path = choose_folder(dialog, "Select input folder")
        if path:
            in_path[0] = path
            btn.set_label(os.path.basename(path))

    in_btn.connect("clicked", on_in_clicked)
    grid.attach(Gtk.Label(label="Input folder:", xalign=0), 0, 1, 1, 1)
    grid.attach(in_btn, 1, 1, 1, 1)

    out_btn = Gtk.Button(label="(none selected)")
    out_path = [None]

    def on_out_clicked(btn):
        path = choose_folder(dialog, "Select output folder")
        if path:
            out_path[0] = path
            btn.set_label(os.path.basename(path))

    out_btn.connect("clicked", on_out_clicked)
    grid.attach(Gtk.Label(label="Output folder:", xalign=0), 0, 2, 1, 1)
    grid.attach(out_btn, 1, 2, 1, 1)

    box.pack_start(grid, True, True, 0)
    dialog.show_all()

    if dialog.run() != Gtk.ResponseType.OK:
        dialog.destroy()
        return procedure.new_return_values(Gimp.PDBStatusType.CANCEL, GLib.Error())

    corner_pct = corner_spin.get_value()
    input_folder = in_path[0]
    output_folder = out_path[0]
    dialog.destroy()

    if not input_folder or not output_folder:
        Gimp.message("Both input and output folders must be selected.")
        return procedure.new_return_values(
            Gimp.PDBStatusType.EXECUTION_ERROR, GLib.Error())

    files = [f for f in os.listdir(input_folder)
             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if not files:
        Gimp.message("No PNG or JPEG files found in input folder.")
        return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())

    processed = 0
    errors = []

    for filename in sorted(files):
        filepath = os.path.join(input_folder, filename)
        try:
            in_file = Gio.File.new_for_path(filepath)
            img = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, in_file)

            base = os.path.splitext(filename)[0]
            output_path = os.path.join(output_folder, base + ".png")

            if process_image(img, output_path, corner_pct):
                processed += 1
            else:
                errors.append(f"{filename}: too small to crop")

            img.delete()
        except Exception as e:
            errors.append(f"{filename}: {e}")

    msg = f"Processed {processed}/{len(files)} images."
    if errors:
        msg += "\nErrors:\n" + "\n".join(errors)
    Gimp.message(msg)
    return procedure.new_return_values(Gimp.PDBStatusType.SUCCESS, GLib.Error())


class ProxyCropper(Gimp.PlugIn):

    def do_query_procedures(self):
        return ["proxy-cropper-current", "proxy-cropper-batch"]

    def do_set_i18n(self, name):
        return False

    def do_create_procedure(self, name):
        if name == "proxy-cropper-current":
            procedure = Gimp.ImageProcedure.new(
                self, name, Gimp.PDBProcType.PLUGIN,
                run_current_image, None)
            procedure.set_image_types("*")
            procedure.set_menu_label("Proxy Cropper (Current Image)")
            procedure.add_menu_path('<Image>/Filters/')
            procedure.set_documentation(
                "Crop bleed and round corners on the current image",
                "Removes bleed margins and applies rounded corners with "
                "transparency, then exports as PNG.",
                name)
            procedure.set_attribution(
                "Proxy Cropper", "Proxy Cropper", "2026")
            return procedure

        if name == "proxy-cropper-batch":
            procedure = Gimp.ImageProcedure.new(
                self, name, Gimp.PDBProcType.PLUGIN,
                run_batch, None)
            procedure.set_image_types("*")
            procedure.set_menu_label("Proxy Cropper (Batch Directory)")
            procedure.add_menu_path('<Image>/Filters/')
            procedure.set_documentation(
                "Batch crop bleed and round corners on a directory of images",
                "Processes all PNG/JPEG images in a directory: removes bleed "
                "margins, applies rounded corners with transparency, and "
                "exports as PNG.",
                name)
            procedure.set_attribution(
                "Proxy Cropper", "Proxy Cropper", "2026")
            return procedure

        return None


Gimp.main(ProxyCropper.__gtype__, sys.argv)
