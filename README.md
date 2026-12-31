# Broom: Buhay Rider

A free 3D browser game about being a motorcycle rider in the Philippines. Plain ES modules, no build step.

- `game/` is the whole website. `index.html` turns the game sideways on upright phones; `play.html` is the game itself. Run it with `cd game && python3 -m http.server`, then open http://localhost:8000.
- `supabase/setup.sql` creates the online save table.
- `tools/` holds the asset, sound and test scripts. The site does not need it.

## Turn on online accounts (free)

1. Create a project at supabase.com (free plan).
2. Open SQL Editor, paste `supabase/setup.sql` and press Run.
3. Open Project Settings > API. Copy the Project URL and the publishable (anon) key into `game/js/config.js`. Never use the secret or service_role key.
4. Upload the `game` folder to a free host such as Cloudflare Pages or Netlify.
5. In Supabase, open Authentication > URL Configuration and set Site URL to your game's address.

See `CREDITS.md` for models, textures, fonts and map data. The credits must stay with the game.
