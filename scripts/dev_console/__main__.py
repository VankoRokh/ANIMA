"""Entry point: Tk imports не затрагивают headless CLI."""
import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(description='Локальная ANIMA Development Console (A6.1)')
    parser.add_argument('--smoke', action='store_true', help='Короткий GUI smoke с автоматическим закрытием')
    args = parser.parse_args(argv)
    try:
        import tkinter as tk
        from .app import Console
    except ImportError as exc:
        print(f'Development Console: tkinter/ttk недоступны: {exc}. CLI A2–A4 остаются доступны.', file=sys.stderr)
        return 2
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print(f'Development Console: невозможно открыть Tk display: {exc}. Проверьте desktop session/DISPLAY.', file=sys.stderr)
        return 2
    try:
        app = Console(root, smoke=args.smoke)
    except Exception as exc:
        root.destroy()
        print(f'Development Console: ошибка инициализации: {exc}', file=sys.stderr)
        return 2
    root.mainloop()
    return app.exit_code


if __name__ == '__main__':
    raise SystemExit(main())
