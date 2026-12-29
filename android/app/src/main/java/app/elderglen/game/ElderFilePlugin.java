package app.elderglen.game;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.provider.DocumentsContract;
import android.provider.OpenableColumns;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/**
 * "Save to file" in the app (#1192): the WebView ignores a download link, so Android's own
 * "save as" sheet asks the player where the file goes, and the text is written there.
 */
@CapacitorPlugin(name = "ElderFile")
public class ElderFilePlugin extends Plugin {
  /** The text waiting for the sheet to close. */
  private String pending;

  @PluginMethod
  public void save(PluginCall call) {
    String filename = call.getString("filename");
    String text = call.getString("text");
    if (filename == null || text == null) {
      call.reject("filename and text are needed");
      return;
    }
    // Capacitor puts the call's data in the saved instance state, which has a small size
    // limit, so the text is kept here instead.
    pending = text;
    call.getData().remove("text");
    Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
    intent.addCategory(Intent.CATEGORY_OPENABLE);
    intent.setType("application/json");
    intent.putExtra(Intent.EXTRA_TITLE, filename);
    try {
      startActivityForResult(call, intent, "saveResult");
    } catch (RuntimeException e) {
      pending = null;
      call.reject("No app can save the file", e);
    }
  }

  @ActivityCallback
  private void saveResult(PluginCall call, ActivityResult result) {
    String text = pending;
    pending = null;
    if (call == null) return;
    Intent data = result.getData();
    Uri uri = data == null ? null : data.getData();
    if (result.getResultCode() != Activity.RESULT_OK || uri == null) {
      call.resolve(new JSObject().put("saved", false));
      return;
    }
    if (text == null) {
      // The app was closed behind the sheet and the text went with it. The chosen file may be an
      // older save, which nothing has touched yet, so it is left alone.
      call.reject("The text was lost");
      return;
    }
    // Off the main thread: a cloud folder can be slow.
    execute(() -> write(call, uri, text));
  }

  private void write(PluginCall call, Uri uri, String text) {
    ContentResolver resolver = getContext().getContentResolver();
    try {
      try (OutputStream out = resolver.openOutputStream(uri, "wt")) {
        out.write(text.getBytes(StandardCharsets.UTF_8));
      }
    } catch (Exception e) {
      // Do not leave an empty or half written file behind.
      try {
        DocumentsContract.deleteDocument(resolver, uri);
      } catch (Exception ignored) {
        // Not every folder allows it.
      }
      call.reject("Could not write the file", e);
      return;
    }
    JSObject saved = new JSObject().put("saved", true);
    try (Cursor c =
        resolver.query(uri, new String[] {OpenableColumns.DISPLAY_NAME}, null, null, null)) {
      if (c != null && c.moveToFirst()) saved.put("name", c.getString(0));
    } catch (Exception ignored) {
      // The page then shows the name it offered.
    }
    call.resolve(saved);
  }
}
