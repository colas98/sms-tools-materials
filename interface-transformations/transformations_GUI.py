import sys
import matplotlib
import tkinter as tk
from contextlib import suppress

matplotlib.use("Agg")
matplotlib.rcParams["toolbar"] = "toolbar2"
matplotlib.rcParams["interactive"] = False

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import os
from tkinter import BOTH, END, Entry, Frame, Tk, TOP, Toplevel
from notebook import notebook  # window with tabs
from stftMorph_GUI_frame import *
from sineTransformations_GUI_frame import *
from harmonicTransformations_GUI_frame import *
from stochasticTransformations_GUI_frame import *
from hpsTransformations_GUI_frame import *
from hpsMorph_GUI_frame import *


def fit_window_to_screen(root, margin_x=80, margin_y=120):
    root.update_idletasks()
    width = min(root.winfo_reqwidth(), root.winfo_screenwidth() - margin_x)
    height = min(root.winfo_reqheight(), root.winfo_screenheight() - margin_y)
    root.geometry(f"{width}x{height}+0+0")
    root.minsize(640, 480)
    root.resizable(True, True)


def install_embedded_plot_viewer(root):
    def embedded_show(*args, **kwargs):
        block = kwargs.pop("block", True)
        figures = [plt.figure(num) for num in plt.get_fignums()]
        last_window = None

        for fig in figures:
            manager = getattr(getattr(fig, "canvas", None), "manager", None)
            native_window = getattr(manager, "window", None)
            if native_window is not None:
                with suppress(Exception):
                    native_window.withdraw()

            existing_window = getattr(fig, "_sms_plot_window", None)
            if existing_window is not None and existing_window.winfo_exists():
                existing_window.deiconify()
                existing_window.lift()
                canvas = getattr(fig, "_sms_plot_canvas", None)
                if canvas is not None:
                    canvas.draw_idle()
                last_window = existing_window
                continue

            window = Toplevel(root)
            plot_title = fig._suptitle.get_text() if fig._suptitle else f"Plot {fig.number}"
            window.title(f"{WINDOW_LABEL} - {plot_title}" if WINDOW_LABEL else plot_title)
            window.minsize(640, 480)

            container = Frame(window)
            container.pack(fill=BOTH, expand=1)

            canvas = FigureCanvasTkAgg(fig, master=container)
            toolbar = NavigationToolbar2Tk(canvas, container, pack_toolbar=False)
            toolbar.update()
            toolbar.pack(fill="x")
            canvas.get_tk_widget().pack(fill=BOTH, expand=1)
            canvas.draw()

            fig._sms_plot_window = window
            fig._sms_plot_canvas = canvas

            def close_window(current_fig=fig, current_window=window):
                current_fig._sms_plot_window = None
                current_fig._sms_plot_canvas = None
                plt.close(current_fig)
                current_window.destroy()

            window.protocol("WM_DELETE_WINDOW", close_window)
            last_window = window

        if block and last_window is not None:
            last_window.wait_visibility()

    plt.show = embedded_show
    plt.ioff()


def install_audio_button_style():
    if getattr(tk.Button, "_sms_audio_style_installed", False):
        return

    original_init = tk.Button.__init__

    def styled_init(self, master=None, cnf=None, **kw):
        cnf = {} if cnf is None else dict(cnf)
        text = kw.get("text", cnf.get("text"))

        if isinstance(text, str) and (text == ">" or text.startswith("> ")):
            styled_text = "▶ Play" if text == ">" else f"▶{text[1:]}"

            if "text" in kw:
                kw["text"] = styled_text
                kw.setdefault("width", max(10, len(styled_text)))
                kw.setdefault("font", ("TkDefaultFont", 11, "bold"))
                kw.setdefault("padx", 6)
                kw.setdefault("pady", 2)
            else:
                cnf["text"] = styled_text
                cnf.setdefault("width", max(10, len(styled_text)))
                cnf.setdefault("font", ("TkDefaultFont", 11, "bold"))
                cnf.setdefault("padx", 6)
                cnf.setdefault("pady", 2)

        original_init(self, master, cnf, **kw)

    tk.Button.__init__ = styled_init
    tk.Button._sms_audio_style_installed = True


def parse_args():
    import argparse

    parser = argparse.ArgumentParser(
        description="sms-tools transformations GUI. Optionally open a tab with its fields pre-filled.",
        epilog=(
            "example: python transformations_GUI.py --tab HPS --file speech-female.wav "
            "window=blackman M=1025 \"freqScaling=[0, 1.5, 1, 1.5]\" --analyze --transform --label E8"
        ),
    )
    parser.add_argument("--tab", help="tab to open: " + ", ".join(TAB_NAMES))
    parser.add_argument("--file", help="input sound (path, or a file name inside ../sounds)")
    parser.add_argument("--analyze", action="store_true", help="press the Analysis/Synthesis button")
    parser.add_argument("--transform", action="store_true", help="press Apply Transformation (after --analyze)")
    parser.add_argument("--label", help="name shown in the title of the main window and its plot windows")
    parser.add_argument(
        "params", nargs="*", metavar="name=value",
        help="field values, named as the frame attributes (window, M, N, t, ..., freqScaling, timeScaling, ...)",
    )
    return parser.parse_args()


def set_frame_fields(frame, input_file, params):
    """Fill the widgets of a GUI frame. Field names match the frame attributes."""
    if input_file:
        path = input_file
        if not os.path.isabs(path) and not os.path.exists(path):
            path = os.path.join(getattr(frame, "sounds_dir", ""), path)
        frame.filelocation.delete(0, END)
        frame.filelocation.insert(0, os.path.abspath(path))

    for item in params:
        if "=" not in item:
            raise SystemExit(f"parameter '{item}' must be name=value")
        name, value = item.split("=", 1)
        if name in ("window", "w_type"):
            frame.w_type.set(value)
            continue
        widget = getattr(frame, name, None)
        if not isinstance(widget, Entry):
            fields = sorted(k for k, v in vars(frame).items() if isinstance(v, Entry) and k != "filelocation")
            raise SystemExit(f"unknown field '{name}'. Available: window, {', '.join(fields)}")
        widget.delete(0, END)
        widget.insert(0, value)


TAB_NAMES = ["STFT Morph", "Sine", "Harmonic", "Stochastic", "HPS", "HPS Morph"]
TAB_CLASSES = [
    StftMorph_frame, SineTransformations_frame, HarmonicTransformations_frame,
    StochasticTransformations_frame, HpsTransformations_frame, HpsMorph_frame,
]

args = parse_args()
tab_lookup = {name.lower(): i for i, name in enumerate(TAB_NAMES)}
if args.tab is not None and args.tab.lower() not in tab_lookup:
    raise SystemExit(f"unknown tab '{args.tab}'. Available: {', '.join(TAB_NAMES)}")
if args.tab is None and (args.file or args.params or args.analyze or args.transform):
    raise SystemExit("--file, name=value, --analyze and --transform need --tab")

WINDOW_LABEL = args.label

root = Tk()
root.title(f"{args.label} - sms-tools transformations GUI" if args.label else "sms-tools transformations GUI")

# Set larger default window size
root.geometry("1200x800")
root.minsize(900, 600)

install_audio_button_style()
install_embedded_plot_viewer(root)

# Create a single notebook instance and pack its frames
nb = notebook(root, TOP)
nb.rb_fr.pack(side=TOP, fill=X)
nb.screen_container.pack(fill=BOTH, expand=1)


def build_tab(parent, name, cls):
    obj = cls(parent)
    if isinstance(obj, Frame):  # some tabs are Frame subclasses that must be packed
        obj.pack(fill=BOTH, expand=True)
    built_frames[name] = obj


# Frames are built lazily: only when the tab is first selected.
built_frames = {}
tab_frames = []
for name, cls in zip(TAB_NAMES, TAB_CLASSES):
    fr = Frame(nb())
    nb.add_screen(fr, name, build_func=lambda f, n=name, c=cls: build_tab(f, n, c))
    tab_frames.append(fr)

if args.tab is None:
    nb.display(tab_frames[0])
else:
    index = tab_lookup[args.tab.lower()]
    name = TAB_NAMES[index]
    nb.choice.set(index)
    nb.display(tab_frames[index])
    frame = built_frames[name]
    set_frame_fields(frame, args.file, args.params)

    def run_actions():
        if args.analyze:
            frame.analysis()
        if args.transform:
            frame.transformation_synthesis()

    if args.analyze or args.transform:
        root.after(300, run_actions)

fit_window_to_screen(root)
nb._grow_to_fit(nb.active_fr)
root.mainloop()
