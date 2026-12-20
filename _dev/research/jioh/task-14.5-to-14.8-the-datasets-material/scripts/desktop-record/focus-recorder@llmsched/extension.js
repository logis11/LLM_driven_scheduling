// Writes the window holding the focus to $XDG_RUNTIME_DIR/focus-recorder on
// every change of focus: the owning process's pid (as Mutter reports it),
// the WM class, the GTK application id, the sandboxed app id, the title.
// It runs inside gnome-shell and starts no process, so the desktop record
// is read with the focus beside it (14.4's third check).
import GLib from 'gi://GLib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class FocusRecorder extends Extension {
    enable() {
        this._id = global.display.connect('notify::focus-window', () => this._write());
        this._write();
    }

    disable() {
        global.display.disconnect(this._id);
        this._id = 0;
    }

    _write() {
        const w = global.display.focus_window;
        const fields = w
            ? [w.get_pid(), w.get_wm_class(), w.get_gtk_application_id(), w.get_sandboxed_app_id(), w.get_title()]
            : ['none'];
        const line = fields.map(f => `${f ?? ''}`.replace(/[\t\n]/g, ' ')).join('\t') + '\n';
        GLib.file_set_contents(`${GLib.get_user_runtime_dir()}/focus-recorder`, line);
    }
}
