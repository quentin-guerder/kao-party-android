# Plein écran dans l'app Android : barres du système masquées (elles réapparaissent d'un glissé depuis le bord),
# contenu dessiné jusque sous l'encoche de la caméra. Réécrit MainActivity.java après « npx cap add android ».
import glob, re
chemins = glob.glob('android/app/src/main/java/**/MainActivity.java', recursive=True)
assert chemins, 'MainActivity.java introuvable'
p = chemins[0]
paquet = re.search(r'^package\s+([\w.]+);', open(p).read(), re.M).group(1)
open(p, 'w').write(f'''package {paquet};

import android.os.Build;
import android.os.Bundle;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{
    @Override
    public void onCreate(Bundle etat) {{ super.onCreate(etat); pleinEcran(); }}

    @Override
    public void onResume() {{ super.onResume(); pleinEcran(); }}

    @Override
    public void onWindowFocusChanged(boolean focus) {{ super.onWindowFocusChanged(focus); if (focus) pleinEcran(); }}

    private void pleinEcran() {{
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {{
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(lp);
        }}
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
    }}
}}
''')
print('Plein écran activé dans', p)
