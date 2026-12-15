package dev.digivas.usbcopy;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.provider.DocumentsContract;
import android.util.Log;
import android.widget.TextView;

import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends Activity {
    static final String TAG = "USBCOPY";
    static final String SRC = "/sdcard/Download/PURESHELL-MULTIVERSION-20261215";
    static final String AUTH = "com.android.externalstorage.documents";
    static final String ROOT_DOC = "B640-081C:";
    static final int PICK = 42;
    TextView view;
    SharedPreferences prefs;
    int files = 0, dirs = 0, failed = 0;
    long bytes = 0;

    void line(String s) {
        Log.i(TAG, s);
        runOnUiThread(() -> view.append(s + "\n"));
    }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        view = new TextView(this);
        view.setTextSize(12);
        setContentView(view);
        prefs = getSharedPreferences("usb", MODE_PRIVATE);
        String saved = prefs.getString("tree", null);
        line("usb copy start saved=" + (saved != null));
        if (saved == null) {
            Uri initial = DocumentsContract.buildTreeDocumentUri(AUTH, ROOT_DOC);
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            i.putExtra(DocumentsContract.EXTRA_INITIAL_URI, initial);
            i.addFlags(Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION
                    | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
            try { startActivityForResult(i, PICK); line("picker launched"); }
            catch (Throwable t) { line("PICKER FAIL " + t); }
        } else {
            new Thread(() -> runCopy(Uri.parse(saved))).start();
        }
    }

    @Override protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req != PICK) return;
        if (res != RESULT_OK || data == null || data.getData() == null) {
            line("picker cancelled res=" + res); return;
        }
        Uri tree = data.getData();
        int fl = data.getFlags() & (Intent.FLAG_GRANT_READ_URI_PERMISSION
                | Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        try { getContentResolver().takePersistableUriPermission(tree, fl); }
        catch (Throwable t) { line("PERSIST FAIL " + t); }
        prefs.edit().putString("tree", tree.toString()).apply();
        line("tree granted " + tree);
        new Thread(() -> runCopy(tree)).start();
    }

    void runCopy(Uri tree) {
        ContentResolver cr = getContentResolver();
        File src = new File(SRC);
        if (!src.isDirectory()) { line("SOURCE MISSING " + SRC); return; }
        Uri parent = DocumentsContract.buildDocumentUriUsingTree(tree,
                DocumentsContract.getTreeDocumentId(tree));
        line("parent " + parent);
        try { walk(cr, src, parent, ""); }
        catch (Throwable t) { line("FATAL " + t); return; }
        line("DONE dirs=" + dirs + " files=" + files + " bytes=" + bytes + " failed=" + failed);
    }

    void walk(ContentResolver cr, File dir, Uri parent, String prefix) {
        File[] kids = dir.listFiles();
        if (kids == null) { line("LIST FAILED " + dir); failed++; return; }
        for (File f : kids) {
            boolean isDir = f.isDirectory();
            String mime = isDir ? DocumentsContract.Document.MIME_TYPE_DIR : "application/octet-stream";
            Uri u;
            try {
                u = DocumentsContract.createDocument(cr, parent, mime, f.getName());
            } catch (Throwable t) {
                line("CREATE FAIL " + prefix + f.getName() + " " + t); failed++; continue;
            }
            if (u == null) { line("CREATE NULL " + prefix + f.getName()); failed++; continue; }
            line("created " + prefix + f.getName() + " -> " + u);
            if (isDir) { dirs++; walk(cr, f, u, prefix + f.getName() + "/"); continue; }
            try (InputStream in = new FileInputStream(f);
                 OutputStream out = cr.openOutputStream(u)) {
                if (out == null) { line("OPEN OUT NULL " + prefix + f.getName()); failed++; continue; }
                byte[] buf = new byte[65536]; int n; long total = 0;
                while ((n = in.read(buf)) > 0) { out.write(buf, 0, n); total += n; }
                out.flush();
                files++; bytes += total;
                line("written " + prefix + f.getName() + " " + total);
            } catch (Throwable t) {
                line("WRITE FAIL " + prefix + f.getName() + " " + t); failed++;
            }
        }
    }
}
