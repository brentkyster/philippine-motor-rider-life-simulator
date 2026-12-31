# Broom: Buhay Rider

A free 3D browser game about being a motorcycle rider in the Philippines. Plain ES modules, no build step.

- `game/` is the whole website. `index.html` turns the game sideways on upright phones; `play.html` is the game itself. Run it with `cd game && python3 -m http.server`, then open http://localhost:8000.
- `supabase/setup.sql` creates the online save table.
- `tools/` holds the asset, sound and test scripts. The site does not need it.

## Publish it (free)

**GitHub Pages:** in this repository open Settings > Pages. Under Source choose "Deploy from a branch", then branch `main` and folder `/ (root)`, and press Save. A few minutes later the game is at `https://YOUR-NAME.github.io/REPOSITORY-NAME/`. Every change saved to `main` updates it.

**Cloudflare Pages or Netlify:** connect this repository, leave the build command empty and set the output (publish) folder to `game`.

## Turn on online accounts (free)

1. Create a project at supabase.com (free plan).
2. Open SQL Editor, paste all of `supabase/setup.sql` and press Run.
3. Open Settings > API Keys and copy the publishable key (`sb_publishable_...`). Copy the Project URL from the Connect button. Put both in `game/js/config.js`. Never use the secret or service_role key.
4. In Authentication > URL Configuration set Site URL to the game's address and add the same address followed by `**` to Redirect URLs.
5. In Authentication > Sign In / Providers > Email turn off "Confirm email", or set up your own email sender (custom SMTP). Supabase's built-in sender only reaches your own team, so without this new players can never confirm. "Forgot password" emails also need custom SMTP.

See `CREDITS.md` for models, textures, fonts and map data. The credits must stay with the game.
