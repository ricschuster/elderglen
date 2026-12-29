package app.elderglen.game;

import android.os.Build;
import android.os.Bundle;
import android.view.WindowManager;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
  @Override
  public void onCreate(Bundle savedInstanceState) {
    // Plugins register before the bridge starts.
    registerPlugin(ElderHostPlugin.class);
    registerPlugin(ElderFilePlugin.class);
    super.onCreate(savedInstanceState);
    // Keep the screen on and undimmed while the game is in front.
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    // Draw into the camera cutout in landscape (a phone's punch hole), so the
    // game fills the whole screen. Android 9 and later; older ones ignore it.
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
      getWindow().getAttributes().layoutInDisplayCutoutMode =
          WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
    }
    hideSystemBars();
    // Back closes the open panel, as Escape does. The page answers false on the title
    // screen (or before it has loaded), and only then does the game step aside.
    getOnBackPressedDispatcher()
        .addCallback(
            this,
            new OnBackPressedCallback(true) {
              @Override
              public void handleOnBackPressed() {
                getBridge()
                    .getWebView()
                    .evaluateJavascript(
                        "!!(window.elderBack && window.elderBack())",
                        used -> {
                          if (!"true".equals(used)) moveTaskToBack(true);
                        });
              }
            });
  }

  @Override
  public void onWindowFocusChanged(boolean hasFocus) {
    super.onWindowFocusChanged(hasFocus);
    if (hasFocus) hideSystemBars();
  }

  /** Full screen: hide the status and navigation bars, swipe to show them. */
  private void hideSystemBars() {
    WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
    WindowInsetsControllerCompat controller =
        WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
    controller.hide(WindowInsetsCompat.Type.systemBars());
    controller.setSystemBarsBehavior(
        WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
  }
}
