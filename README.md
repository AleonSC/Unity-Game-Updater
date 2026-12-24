# Game Updater

A small Windows app that keeps game folders up to date from GitHub with one click.
Point it at a repo and a folder on your PC; **Update** downloads the latest version
and copies it in, backing up everything it replaces so **Undo last update** can put
it back.

Made for keeping a Unity project's `Assets/Scripts` in step with the code on GitHub,
but it works for any folder: a game's files, mods, tools.

## Adding a game

Click **Add...** and paste the repo's GitHub link. A link to a folder on a branch
(e.g. `https://github.com/AleonSC/PixelClicker/tree/<branch>/Assets/Scripts`) fills in
the branch and folder too. Then:

- **Get:** *the latest on branch* (every push to that branch is an update), or
  *the latest release* (optionally a file attached to it, e.g. `windows.zip`; zips are
  unpacked, other files copied as they are).
- **Folder in the repo:** copy just this folder, e.g. `Assets/Scripts`. Blank copies everything.
- **Copy into:** the folder on your PC, e.g. your Unity project's `Assets\Scripts`.
- **Remove everything that isn't in the repo:** keeps the folder an exact copy, so your own
  files in it go too. Leave it off for a whole Unity project: it would remove what Unity made,
  such as `Library`. Files deleted from the repo don't need it (see below).
- **Never touch:** files or folders that are never changed or removed, e.g.
  `settings.ini; saves/*; *.cfg`.

## Updating

It checks for updates when it starts (or press **Check** / F5). The list shows what's
installed, the latest version and whether it's up to date. **Update** (or Enter) updates
the selected game; **Update all** does every one.

Files that were renamed or deleted in the repo are removed from the folder too, with their
`.meta` files, so old scripts don't linger and stop Unity compiling. Only files that came
from the repo are: your own stay, and so do ones you changed since (it says so). It knows
which those are from the version that's installed.

With **Show changes first** ticked, it lists what will change (changed, new and removed
files) and asks before touching anything. An update that would remove most of a folder
always asks, in case the wrong folder was picked. Hidden and read-only files are replaced
like any other. If a file can't be replaced (the game or Unity is using it, say), nothing
is changed. The last five updates of each game are backed up in `%APPDATA%\GameUpdater\backups`.

Unity can stay open while it updates; it picks up the new scripts when you switch back
to it.

## Unity projects

Point **Copy into** at the folder the files belong in, e.g. for `Assets/Scripts` in the
repo, your project's `Assets\Scripts` (not the project folder or its `Assets` folder,
where the scripts would land beside the real ones: Unity either ignores them or sees every
script twice and stops compiling). Game Updater notices if you pick one of those and
offers the right folder, warns if the folder is a built game (scripts there do nothing
until it's rebuilt in Unity), and after each update warns if the project has old copies of
the same scripts elsewhere, which also stop Unity compiling.

If the game still doesn't change after an update, look at Unity's Console: while there's
a compile error, Unity keeps running the old code. Unity also only reloads scripts when
you switch back to it (or press Ctrl+R if *Auto Refresh* is off), and not while it's
playing.

## Private repos

Public repos need nothing. For a private repo (or more than 60 checks an hour), add a
GitHub token in **Settings...**: a fine-grained token with read-only access to Contents.

## Installing

Download **GameUpdater-Setup.exe** from the latest release
(https://github.com/AleonSC/unity-game-updater/releases/latest). It installs for your user
only (no admin password). **Update Game Updater**, at the bottom right, gets the newest
version, installs it and starts the app again; when there is one, the button says which.
**GameUpdater-portable.zip** runs without installing but can't update itself.

Every push to the default branch builds a numbered release on GitHub Actions
(`.github/workflows/build-windows.yml`), after self-testing the app and its installer.

### Building it yourself

On Windows with Python 3.10+, run `build.bat`. Running from source needs nothing but
Python: `python run_game_updater.py`.
