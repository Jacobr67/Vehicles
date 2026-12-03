package vehicles;

import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.graphics.Color;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.graphics.g2d.BitmapFont;
import com.badlogic.gdx.graphics.g2d.GlyphLayout;
import com.badlogic.gdx.graphics.g2d.SpriteBatch;

/** Small speed readout, bottom right, while you drive any land vehicle. */
final class Hud {
    private Hud() {}

    private static SpriteBatch batch;
    private static BitmapFont font;
    private static final GlyphLayout layout = new GlyphLayout();
    private static float shown;

    /** false = no font (logged once by ModFont): nothing to draw */
    private static boolean ensure() {
        if (batch == null) {
            font = ModFont.get(VehiclesMod.ID);
            if (font == null) return false;
            batch = new SpriteBatch(100);
        }
        return true;
    }

    static void draw(Object vehicle, String name) {
        if (!ensure()) return;
        int w = Gdx.graphics.getWidth(), h = Gdx.graphics.getHeight();
        if (w <= 0 || h <= 0) return;
        float kmh = GameBridge.speedKmh(vehicle);
        shown += (kmh - shown) * 0.2f;                              // calm the number down a bit
        Gdx.gl.glViewport(0, 0, Gdx.graphics.getBackBufferWidth(), Gdx.graphics.getBackBufferHeight());
        Gdx.gl.glDisable(GL20.GL_DEPTH_TEST);
        Gdx.gl.glDisable(GL20.GL_CULL_FACE);
        Gdx.gl.glDisable(GL20.GL_SCISSOR_TEST);
        Gdx.gl.glActiveTexture(GL20.GL_TEXTURE0);
        batch.getProjectionMatrix().setToOrtho2D(0, 0, w, h);
        float s = Math.max(0.8f, h / 1080f);
        batch.begin();
        font.getData().setScale(s * 1.05f);                        // the HUD font is drawn at 30 px
        String num = String.valueOf(Math.round(shown));
        layout.setText(font, num);
        float x = w - 40f * s - layout.width - 52f * s, y = 120f * s;
        font.setColor(0f, 0f, 0f, 0.6f); font.draw(batch, num, x + 2f * s, y - 2f * s);
        font.setColor(Color.WHITE); font.draw(batch, num, x, y);
        font.getData().setScale(s * 0.55f);
        font.setColor(0.8f, 0.85f, 0.9f, 0.9f);
        font.draw(batch, "km/h", w - 40f * s - 46f * s, y - 4f * s);
        if (name != null) font.draw(batch, name, x, y + 26f * s);
        batch.end();
    }

    static void dispose() {
        try { if (batch != null) batch.dispose(); } catch (Throwable ignored) {}
        batch = null;
    }
}
