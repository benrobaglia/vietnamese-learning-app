# Đi: learning Vietnamese on the commute

Short Vietnamese lessons for complete beginners, built around real recordings of Southern speakers.
The course follows the train line from Sài Gòn to Hà Nội, and each stop is a topic.

> **No Vietnamese speaker has checked this content yet.** Lesson audio and phrases come from a 1967 textbook, matched to its
> tapes with speech and text recognition, so some wording is dated. The vocabulary example sentences were written by an AI
> model. Corrections are welcome.

## What is here

| Folder | Contents |
|---|---|
| `research/lessons` | The lesson player: 29 starter lessons on tones and sounds (A0), 44 A1 lessons and an A1 review |
| `research/vocab` | 161 A1–A2 words with meanings, examples, pictures and a quiz |
| `research/syllabus` | The full route, A0 to B2, with links to free courses for each stop |
| `research/fsi-*` | Clips cut from the tapes, one folder per lesson, each with a `manifest.json` |
| `research/fsi-source` | Transcripts and page readings used to cut the clips |
| `research/tools` | The scripts that build all of this |

## Run it

The pages are plain HTML and need only a local web server:

```bash
python3 -m http.server 8766 --bind 127.0.0.1 --directory research/lessons
```

Then open <http://localhost:8766>. For the vocabulary, use `--directory research/vocab`.

The Explain button and saving progress to an account work only when the page is opened as a Claude artifact. The links between
the lesson and vocabulary pages also point to the author's private artifacts, so they will not open for other people.

## What is left out

- **Vocabulary audio.** It was made with the macOS voice "Linh", which Apple's licence does not allow to be published.
  Without it the vocabulary pages work but are silent. To make your own copy on a Mac, install the Vietnamese voice Linh and
  the Xcode command line tools, then run `python3 -I research/tools/vocab_build.py research`.
- **The original tapes and scanned books.** They are large and available from the
  [FSI Vietnamese archive](https://fsi-languages.yojik.eu/languages/FSI/fsi-vietnamese). The scripts expect them in
  `research/fsi-source`.

## Credits

Lesson recordings and text are from the *Vietnamese Basic Course* (Foreign Service Institute, U.S. Department of State, 1967),
a work of the U.S. government in the public domain in the United States. This project is not affiliated with or endorsed by the
Foreign Service Institute or the Department of State.

The order of topics in the vocabulary and syllabus also draws on [Basic Vietnamese](https://openbooks.lib.msu.edu/vietnamese/)
by Tung Hoang, Michigan State University (CC BY-NC). `research/syllabus/syllabus.json` lists every course the syllabus links to,
with its author and licence.
