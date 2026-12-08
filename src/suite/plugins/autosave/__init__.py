from thonny import get_workbench

INTERVAL_MS = 5000
OPTION_NAME = "autosave.enabled"

def _autosave():
    wb = get_workbench()
    try:
        if wb.get_option(OPTION_NAME):
            for editor in wb.get_editor_notebook().get_all_editors():
                try:
                    if editor.get_filename() and editor.is_modified():
                        editor.save_file(ask_filename=False)
                except Exception as e:
                    print("autosave error:", e)
    finally:
        wb.after(INTERVAL_MS, _autosave)


def load_plugin():
    wb = get_workbench()
    wb.set_default(OPTION_NAME, False)
    wb.add_command(
        command_id="toggle_autosave",
        menu_name="tools",
        command_label="Autosave",
        handler=None,
        flag_name=OPTION_NAME,
        group=100,
    )
    wb.after(INTERVAL_MS, _autosave)