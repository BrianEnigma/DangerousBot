# DangerousBot

DangerousBot is a Mastodon bot that posts a randomly generated "It's dangerous to go alone! Take this $NOUN." screenshot, with a matching image of the noun placed in the scene.

## History

The first version, from 2019, ran as an AWS Lambda function and posted to both Twitter and Mastodon. The current version posts only to Mastodon and runs in a Docker container instead of on AWS Lambda. The posts below describe the earlier version, so their Twitter and Lambda details no longer apply.

Background reading:

- [The Netninja blog post introducing the project](https://netninja.com/2020/01/06/its-dangerous-to-go-alone-take-this-noun/), which describes the original version that posted to Twitter and Mastodon from AWS Lambda.
- [My AdjectiveNoun Bot](https://github.com/BrianEnigma/adjective_noun_bot), which covers setting up the Mastodon app and its credentials. Its AWS Lambda instructions no longer apply to this project.

## How it works

The bot runs in a Docker container on an always-on machine. The container's main process is [supercronic](https://github.com/aptible/supercronic), a cron runner built for containers. It reads `crontab` and runs `fake_lambda.py` on schedule. Each run does the following:

1. Rolls the dice. With `ODDS = N`, a run posts one time in N. `ODDS = 1` posts every run.
2. Picks the image:
   - If the upcoming-images folder contains any `*.png` files, it picks one at random. The filename (without `.png`) becomes the noun, so `Rubber Chicken.png` produces "Take this rubber chicken."
   - If the folder has no `*.png` files, the run posts nothing and logs the error.
3. Uses ImageMagick to composite the image onto `dangerous.png` and add the caption in the `Emulogic.ttf` font. If ImageMagick cannot render the file, the bot renames it to `<Noun>.png.BAD` so that later runs skip it, and tries another `*.png` file from the folder. If no file renders, the run posts nothing.
4. Posts the result to Mastodon. A file taken from the upcoming folder is deleted after a successful render, so each queued image is used once.

### Schedule

The schedule lives in `crontab`:

```
0 6,18 * * * python /app/fake_lambda.py
```

That means 6:00am and 6:00pm. The times are in the container's timezone, which `compose.yaml` sets with `TZ: America/Los_Angeles`, so they stay at 6am and 6pm Pacific across daylight-saving changes. To change the schedule, edit `crontab` and run `make start` to rebuild and restart. supercronic logs each job start and finish, along with the job's output, to the container log.

Runs missed while the container or Docker is down are skipped, not made up later.

## Setup

Requirements: Docker Desktop (or another Docker engine with Compose) on a machine that stays on.

1. **Settings.** Copy `local_settings_example.py` to `local_settings.py` and fill in the Mastodon credentials. `local_settings.py` is git-ignored and is mounted into the container at runtime rather than built into the image. The Mastodon server URL is set in `dangerousbot.py`.
2. **Upcoming-images folder.** Create the host folder:
   ```sh
   sudo mkdir -p /usr/local/share/dangerous
   sudo chown $USER /usr/local/share/dangerous
   ```
   `compose.yaml` mounts it into the container at `/data/upcoming`, which matches `UPCOMING_DIR` in the settings. On macOS, Docker Desktop only shares certain folders by default, so add `/usr/local/share/dangerous` under **Settings → Resources → File sharing**.
3. **Start the bot:** `make start`.

## Make targets

Run `make` with no arguments to list them.

| Target | What it does |
|---|---|
| `help` | List the targets (the default) |
| `build` | Build the container image |
| `start` | Rebuild if needed and start the bot as a background daemon. The container restarts automatically unless you stop it. |
| `stop` | Stop and remove the running container |
| `post` | Run the bot once now, in a temporary container, without waiting for the schedule. Obeys `DEBUG` and `ODDS`. |
| `console` | Open a `bash` shell in a temporary container. The container has the same environment and volume mounts as the bot. Type `exit` to leave and remove the container. |
| `clean` | Stop the container and remove the built image |
| `distclean` | `clean`, plus delete leftover files from the old Lambda packaging (`package/`, `mastodon/`, `serpapi/`, `dangerousbot.zip`) |

## Day-to-day use

- **Watch the logs:** `docker compose logs -f`
- **Queue an image:** drop `<Noun>.png` into `/usr/local/share/dangerous`. Transparent backgrounds look best. The image is resized to fit 150×150.
- **Run once right now,** without waiting for the schedule: `make post`. This posts for real unless `DEBUG = True`, and it skips the post unless the `ODDS` roll passes.

### Testing safely

Set `DEBUG = True` in `local_settings.py`. In debug mode the bot skips the `ODDS` roll, generates an image, and prints its steps, but does not post to Mastodon and does not delete the queued image. It still renames an image that fails to render to `.BAD`. Temporary files are left in the container's `/tmp` for inspection. Setting `DO_MASTODON = False` also disables posting.

## Files

| File | Purpose |
|---|---|
| `dangerousbot.py` | Entry point (`lambda_handler`): odds roll, generation, Mastodon post |
| `dangerous_generator.py` | Image selection and ImageMagick compositing |
| `fake_lambda.py` | Calls `lambda_handler` once. This is what cron runs. |
| `crontab` | Posting schedule |
| `Dockerfile`, `compose.yaml` | Container image and runtime configuration |
| `dangerous.png`, `Emulogic.ttf` | Background image and font |

## License

Copyright 2020 by Brian Enigma, released under a [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License](http://creativecommons.org/licenses/by-nc-sa/4.0/).
