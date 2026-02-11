from tkinter import Tk, messagebox
import traceback


def _run_flask():
    from service.location_flask_web import app

    app.run(debug=False)
    # server = make_server("127.0.0.1", 5050, app)
    # server.serve_forever()


if __name__ == "__main__":
    # _run_flask()
    try:
        from client.main_app import run_main_application  # type: ignore[import]

        run_main_application()
    except Exception:
        # Show crash reason in a window instead of silent exit
        error_text = traceback.format_exc()
        root = Tk()
        root.withdraw()
        messagebox.showerror("Unexpected error", error_text)
        raise
