[All tools](../SCRIPT_INDEX.md) · W03 · Starter · [Source](../timeline.py)

# Conversation timeline

**Who first mentioned a topic and who asked for an example?**

Reads one turn per line and checks literal [U] and [M] prefixes before matching phrases.

## Reproduce

Use Python 3.11+ standard library. From the checkout root run

```sh
python timeline.py examples/session.txt
```

Lines 1 and 2 have different labels. The last two lines keep their original text.

## Interpretation

The roles come from the file. Quoted speech can match.

## Change one thing

Exchange the two speaker tags and predict which labels disappear.
