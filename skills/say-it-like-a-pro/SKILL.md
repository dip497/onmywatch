---
name: say-it-like-a-pro
description: 'Describe what you want in your own words. Get the expert words for it, each explained on your own example, what you left unsaid, and your request rewritten with those words, ready to paste. Invoke with /say-it-like-a-pro.'
disable-model-invocation: true
argument-hint: '[what you want, in your own words]'
---

# say-it-like-a-pro

The reader knows what they want but not what it is called, so agents and search results keep missing it. Give them the words, then their own request said the way an expert would say it.

Their words: $ARGUMENTS. If that is empty, the last thing they described in this conversation.

Teach and rewrite only. Do not build, fix or edit anything.

## 1. Start from the real thing

- Keep their sentence as they wrote it. You will point back at its parts.
- If it is about code or files here, read them. They often show which problem it really is, and sometimes that the thing already exists: then say where.
- Use the project's own name for a thing when it has one (`CONTEXT.md`, a glossary, the code), and say which expert word it matches.

## 2. Find the problem behind the words

- **They already use the right words:** say so in one line, skip the word list, and give only what they left unsaid and the request.
- **It could be two or three different problems:** list each with the one word that names it and the sign that tells it apart. Use the files to pick one. If they do not settle it, take the likeliest and say what would change your pick.
- **They use a word that means something else to experts:** say that first. A wrong word costs more than no word.
- **No standard word exists:** say so. Never make one up.

## 3. Check every word

Find a real source for each word: official docs, a standard, a paper, a known project. Open the link and confirm the source uses the word this way. If you cannot confirm it, drop the link; if you doubt the word itself, drop the word. With no web access, give the words without links and say they are from memory.

## 4. Reply

Everything above the request fits on one screen, about 300 words. The request is what they came for; the rest is only what they need to trust it and to use the words again.

1. **It is called X.** The main word first, with its meaning in one plain sentence about their own example: "It is called idempotency: clicking Pay twice takes the money once."
2. **The words**: two or three, five only when each changes the build, the biggest change first. Two lines each: the part of their sentence it names, quoted, and what it means on their own example, in short words a new developer knows; then what they can now ask for, and the source link. Every expert word in the reply is either on this list or explained where it stands, the "ask for" lines included.
3. **Who else solved this:** one other field with the same problem under another name, in two sentences: what carries over, and where the comparison breaks.
4. **You did not say:** at most three things that change the build, one line each: the question and your suggested answer.
5. **Say this:** their request rewritten, in one code block, ready to paste.

The rewrite is still their request:

- Same goal and same size. Add no feature.
- Every fact and number they gave stays. Never add a number, limit, tool or rule they did not give: that is what "You did not say" is for. Put those in the request as "Before you build, ask me: ...".
- Name the files when you read them.
- Say how to tell it works, in what a user would see.
