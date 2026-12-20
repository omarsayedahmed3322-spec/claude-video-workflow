# AI Film Skills for Claude

Seven Claude skills that take a one-line idea to a finished short film, in the order of a real workshop. No computer use: Claude never touches your mouse, and the edit is a script.

## سريعاً بالعربي

1. نزّل الريبو وشغّل `bash install.sh`
2. افتح Claude Code في فولدر فاضي واكتب: `Use film-director. My idea: ...`
3. Claude هيمشي معاك خطوة خطوة ويستنى موافقتك بعد كل خطوة
4. إنت اللي بتحط البرومبت في أداة التوليد وبتدفع الكريديت على حسابك. السكيلز نفسها ببلاش

## Install

You need Claude Code, Python 3.9+ and ffmpeg (`brew install ffmpeg` on a Mac).

```bash
git clone https://github.com/aelgazar1998-byte/ai-film-skills.git
cd ai-film-skills
bash install.sh
```

Older copies of the same skills are moved to a backup folder, never overwritten.

## The steps

| Skill | What you get |
|---|---|
| `film-director` | Runs the steps in order and stops for your yes |
| `film-plan` | Script, floor plan and shot list |
| `film-assets` | Character sheet, location, props, voice |
| `film-previz` | Optional camera map for hard moves |
| `film-shot-prompt` | Video prompts ready to paste |
| `film-take-check` | What is wrong with a take, and the smallest fix |
| `film-edit` | The cut: trims, speed ramps, sound, LUT |

Every step saves a file in `film/<project>/`, so you can stop and come back.

## Your first scene

Start small: 30 seconds, 3 shots, 1 character, 1 location.

```text
Use film-director. My idea: a night courier walks into an empty diner.
```

Before you spend credits on the full scene, make the 8-second test clip in `film-assets`. If the face or the place changes there, fix the image, not the video prompt.

## Edit without an editor

```bash
python3 scripts/edit.py 06-edit.json out.mp4 --check   # checks the file, shows the length
python3 scripts/edit.py 06-edit.json out.mp4           # renders
```

Test it on your machine with `python3 scripts/test_edit.py`.

## The official Higgsfield skills

They are not in this repo. Get them from [Higgsfield's workshop page](https://higgsfield.ai/@adilinthewildtempo/blogs/free-higgsfield-workshop-skills), then:

```bash
bash install.sh --official ~/Downloads
```

## Credit

These skills are our own write-up of what we learned from the [Ultimate AI Filmmaking Workshop](https://www.youtube.com/watch?v=38f14vHSCFo) by Higgsfield AI. This project is not affiliated with Higgsfield. Figures such as "70% of video quality comes from the images" are the presenters' opinion. Model names and clip limits change fast, so check them before you start.
