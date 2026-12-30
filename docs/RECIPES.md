# Fange — Playlist Recipe Book

Practical recipes for constructing music selections from embedded
personal metadata.

See also: [Fange Manual](MANUAL.md)

---

# 1. Preparation

Set the two directories used by every recipe below (adjust the
paths to your own layout; see the Fange Manual, section 2):

```bash
MUSIC="$HOME/Musique"
LISTS="$HOME/.local/share/fange/playlists"

mkdir -p "$LISTS"
export FANGE_PLAYLIST_DIR="$LISTS"
```

All subsequent recipes assume these variables are available.

The basic command is:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

Every execution generates the six standard playlists:

```text
Level_0.m3u
Level_1.m3u
Level_2.m3u
Level_3.m3u
Level_4.m3u
Unsorted.m3u
```

Additional selections are introduced through --list.

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ExcellentNoVoices \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false'
```

This creates:

```text
ExcellentNoVoices.m3u
```

Multiple additional playlists can be generated simultaneously.

Unrequested custom playlists remain untouched and can consequently
become outdated.

To import everything that was just generated straight into a
player — instead of importing the `.m3u` files one by one — add
`--import-to` (Audacious must be running; Quod Libet receives
native `.xspf` playlists):

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --import-to=audacious \
    --list ExcellentNoVoices \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false'
```

Without `--import-to`, `fange-rebuild` asks interactively after
the rebuild when run in a terminal, and skips the import
otherwise. `--import-to=none` disables both.

---

# 2. Query language reference

## Operators

| Expression | Meaning |
|---|---|
| FANGE_LEVEL? | Field exists |
| !FANGE_LEVEL | Field absent |
| FANGE_LEVEL=3 | Exactly 3 |
| FANGE_LEVEL!=3 | Present and different from 3 |
| FANGE_LEVEL>2 | Greater than 2 |
| FANGE_LEVEL>=2 | Greater than or equal to 2 |
| FANGE_LEVEL<4 | Less than 4 |
| FANGE_LEVEL<=2 | Less than or equal to 2 |

## Quoting

Always quote individual conditions.

```bash
'FANGE_LEVEL>=3'
```

```bash
'!FANGE_MOOD'
```

```bash
'FANGE_CONTEXT=night walking'
```

This prevents shell interpretation of redirections, wildcards and
history-expansion characters.

Use double quotes when expanding shell variables:

```bash
"FANGE_EVALUATED_DATE>=$begin"
```

## Presence and absence

A missing field never satisfies an ordinary comparison, including !=.

| Stored value | =false | !=true | Present | Absent |
|---|---|---|---|---|
| true | No | No | Yes | No |
| false | Yes | Yes | Yes | No |
| Absent | No | No | No | Yes |

Use explicit absence conditions when looking for unfinished work.

## Text comparisons

Equality and inequality are exact, case-sensitive textual comparisons,
except for calendar date fields.

```text
FANGE_MOOD=melancholic
```

does not match:

```text
FANGE_MOOD=Melancholic
```

Similarly, numerical strings using different representations may
not satisfy exact textual equality.

For example, 0.70 and 0.7 are different strings.

## Numerical comparisons

The operators >, >=, < and <= perform numerical comparisons, except
on fields whose names end with _DATE.

```bash
'FANGE_VOCAL_SCORE>=0.75'
```

Non-numerical values do not satisfy numerical comparisons.

## Date comparisons

All fields ending in _DATE are interpreted as ISO calendar dates.

```bash
'FANGE_EVALUATED_DATE>=2026-01-01'
```

Use YYYY-MM-DD.

## Logical AND

Consecutive conditions constitute an implicit AND.

```bash
--list Concentration \
    'FANGE_LEVEL>=2' \
    'FANGE_VOCAL_BOOL=false' \
    'FANGE_ENERGY=low'
```

All three conditions must be satisfied.

There is no explicit AND keyword.

## Logical OR

Use a separate uppercase OR argument.

```bash
--list Atmosphere \
    'FANGE_MOOD=melancholic' OR \
    'FANGE_MOOD=nostalgic'
```

A track satisfying either condition is included.

## Operator precedence

AND takes precedence over OR.

```bash
--list Selection \
    'FANGE_LEVEL>=3' 'FANGE_MOOD=melancholic' OR \
    'FANGE_LEVEL=4' 'FANGE_MOOD=energetic'
```

Means:

```text
(Level >= 3 AND Melancholic)
             OR
(Level = 4 AND Energetic)
```

To apply a shared restriction to several alternatives, repeat it
in each branch.

There is no parenthesis syntax.

A track satisfying multiple OR branches is included only once.

## General limitations

- No regular expressions.
- No partial text matching.
- No arithmetic between metadata fields.
- No field-to-field comparisons.
- No arbitrary executable expressions.
- No implicit requirement that a track be musically evaluated.
- Unsupported or unreadable music does not participate in queries.

---

# 3. Musical appreciation recipes

## Exact ratings

The standard rating playlists are cumulative.

To obtain mutually exclusive rating categories:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ExactlyZero 'FANGE_LEVEL=0' \
    --list ExactlyOne 'FANGE_LEVEL=1' \
    --list ExactlyTwo 'FANGE_LEVEL=2' \
    --list ExactlyThree 'FANGE_LEVEL=3'
```

Level_4 already corresponds to an exact rating of four.

## Intermediate-quality music

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Intermediate \
        'FANGE_LEVEL>=1' \
        'FANGE_LEVEL<=2'
```

## Good music excluding the highest tier

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list GoodButNotExceptional \
        'FANGE_LEVEL>=2' \
        'FANGE_LEVEL<4'
```

## Album completeness

Find music explicitly retained at the lowest rating:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list AlbumFiller 'FANGE_LEVEL=0'
```

This does not include unevaluated music.

## Previously evaluated music returned to the backlog

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Reopened \
        '!FANGE_LEVEL' \
        'FANGE_EVALUATED_DATE?'
```

This detects tracks without a current rating but with a retained
evaluation date.

---

# 4. Understandable voices

FANGE_VOCAL_BOOL describes the personal classification of
understandable human voices.

It does not necessarily correspond to instrumental music in the
strict musical sense.

A recording containing wordless vocalizations can legitimately be
classified as false.

## Fundamental voice selections

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Vocal \
        'FANGE_VOCAL_BOOL=true' \
    --list NoVoices \
        'FANGE_VOCAL_BOOL=false' \
    --list UnknownVoices \
        '!FANGE_VOCAL_BOOL'
```

These selections do not impose musical quality restrictions.

## Successive no-voice playlists

Reproduce the cumulative appreciation system for music without
understandable human voices:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list NoVoices_0 \
        'FANGE_VOCAL_BOOL=false' \
    --list NoVoices_1 \
        'FANGE_VOCAL_BOOL=false' 'FANGE_LEVEL>=1' \
    --list NoVoices_2 \
        'FANGE_VOCAL_BOOL=false' 'FANGE_LEVEL>=2' \
    --list NoVoices_3 \
        'FANGE_VOCAL_BOOL=false' 'FANGE_LEVEL>=3' \
    --list NoVoices_4 \
        'FANGE_VOCAL_BOOL=false' 'FANGE_LEVEL=4'
```

NoVoices_0 includes unrated music with a definitive voice classification.

## Successive vocal playlists

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Vocal_0 \
        'FANGE_VOCAL_BOOL=true' \
    --list Vocal_1 \
        'FANGE_VOCAL_BOOL=true' 'FANGE_LEVEL>=1' \
    --list Vocal_2 \
        'FANGE_VOCAL_BOOL=true' 'FANGE_LEVEL>=2' \
    --list Vocal_3 \
        'FANGE_VOCAL_BOOL=true' 'FANGE_LEVEL>=3' \
    --list Vocal_4 \
        'FANGE_VOCAL_BOOL=true' 'FANGE_LEVEL=4'
```

## Excellent music for concentration

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Concentration \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false'
```

## Highest-rated music containing understandable voices

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list BestVocal \
        'FANGE_LEVEL=4' \
        'FANGE_VOCAL_BOOL=true'
```

---

# 5. Splitting the evaluation backlog

Unsorted.m3u contains every eligible track awaiting musical evaluation.

It can itself be divided according to other classifications.

## Separate vocal and non-vocal evaluation sessions

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list UnsortedVocal \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_BOOL=true' \
    --list UnsortedNoVoices \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_BOOL=false' \
    --list UnsortedUnknownVoices \
        '!FANGE_LEVEL' \
        '!FANGE_VOCAL_BOOL'
```

UnsortedNoVoices is particularly useful for evaluating new music
while performing activities requiring concentration.

## Unevaluated tracks with strong automatic vocal evidence

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list UnsortedLikelyVocal \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_SCORE>=0.85'
```

## Unevaluated tracks with low vocal activity

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list UnsortedLowVocalActivity \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_P90_SCORE<=0.15'
```

Automatic thresholds are illustrative and should be adjusted according
to observed model behavior.

---

# 6. Vocal classification and automatic analysis

## Outstanding automatic reviews

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list VoiceReview \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL'
```

This is the appropriate diminishing voice classification backlog.

Once a definitive boolean is assigned, reconstruction removes the
track from this selection even though its automatic classification
remains review.

## Prioritize valuable music

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list VoiceReviewGood \
        'FANGE_LEVEL>=2' \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL' \
    --list VoiceReviewExcellent \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL' \
    --list VoiceReviewBest \
        'FANGE_LEVEL=4' \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL'
```

## Resolved automatic reviews

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list VoiceReviewResolved \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        'FANGE_VOCAL_BOOL?'
```

## Missing automatic analysis

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MissingVoiceAnalysis \
        '!FANGE_VOCAL_SCORE' \
    --list MissingCompleteVoiceAnalysis \
        '!FANGE_VOCAL_SCORE' OR \
        '!FANGE_VOCAL_P90_SCORE'
```

## Analysis exists but no definitive classification

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list AnalyzedButUndecided \
        'FANGE_VOCAL_SCORE?' \
        '!FANGE_VOCAL_BOOL'
```

## Definitive classification exists without automatic analysis

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ManualOrUnanalyzed \
        'FANGE_VOCAL_BOOL?' \
        '!FANGE_VOCAL_SCORE'
```

## Separate the two analysis sources

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list OriginalAnalysis \
        'FANGE_VOCAL_SOURCE=original' \
    --list VGGishAnalysis \
        'FANGE_VOCAL_SOURCE=vggish'
```

## Personal and automatic disagreements

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list VoiceDisagreements \
        'FANGE_VOCAL_AUTO_CLASS=vocal' \
        'FANGE_VOCAL_BOOL=false' OR \
        'FANGE_VOCAL_AUTO_CLASS=instrumental' \
        'FANGE_VOCAL_BOOL=true'
```

This identifies disagreements, not necessarily algorithmic mistakes.

## Potential choirs and vocalizations

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list PotentialChoirs \
        'FANGE_VOCAL_BOOL=false' \
        'FANGE_VOCAL_P90_SCORE>=0.85'
```

Possible candidates include wordless choirs, vocal effects, chanting
and false positives.

## Brief but pronounced vocal passages

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list OccasionalVoices \
        'FANGE_VOCAL_SCORE<0.40' \
        'FANGE_VOCAL_P90_SCORE>=0.75'
```

The mean and P90 describe different aspects of the model's output.

A low mean combined with a high P90 may indicate localized vocal
activity within an otherwise predominantly instrumental recording.

## Uncertain numerical classifications

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list AmbiguousVoiceScores \
        'FANGE_VOCAL_SCORE>=0.35' \
        'FANGE_VOCAL_SCORE<=0.65'
```

Scores from different models may not be calibrated identically.
Add a FANGE_VOCAL_SOURCE condition when comparing a specific model.

## Automatic energy, mood and voice analysis

`fange-essentia` (Manual 5.8b) derives `FANGE_ENERGY` from the
maximum short-term loudness (the raw LUFS value lands in
`FANGE_ENERGY_MAX_SCORE`), mood probabilities from Essentia
classifiers into `FANGE_MOOD_<MOOD>_SCORE` and
`FANGE_DANCEABILITY_SCORE`, plus a voice/instrumental
probability into `FANGE_VOCAL_SCORE`
(with `FANGE_VOCAL_AUTO_CLASS` = `vocal`/`instrumental`/
`review`; `FANGE_VOCAL_BOOL` initialised only outside the
review band, never overwriting your own values). No mood
label is derived — `FANGE_MOOD` stays your personal field
and is never written automatically; the probabilities above
are measurements for playlists. It never
overwrites your values: energies you set in the dialog and mood
corrections are preserved. `--force` re-derives deliberately
(after a threshold change, for example). Raw features are
cached, so re-runs and threshold changes do not re-decode the
library:

```bash
fange-essentia "$MUSIC" --scan --limit 3000  # sample first: loudness percentiles
# adjust FANGE_ENERGY_LOW_LUFS / FANGE_ENERGY_HIGH_LUFS in the config
fange-essentia "$MUSIC" --apply           # then the whole library
```

First run: `fange-essentia "$MUSIC" --setup --scan --limit 3000`
creates a managed virtualenv, installs Essentia and
downloads the classifier models (CPU-only). The analysis
itself is resumable — finished tracks land in the cache
immediately, so you can stop anytime (Ctrl-C) and re-run the
same command in short sessions until the library is done.
By default runs go straight to the cache of previous scans
and do not walk the collection again; `--scan` is only for
picking up new or changed files:

```bash
fange-essentia "$MUSIC" --setup --scan --limit 3000   # one-time setup + first scan
fange-essentia "$MUSIC" --apply                # stop anytime; re-run to resume
fange-essentia "$MUSIC" --scan --apply         # after adding new files
```

The automatic scores can drive playlists directly, without
relying on the derived label — handy while your own mood
vocabulary is still settling:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list PartyEnergy \
        'FANGE_MOOD_PARTY_SCORE>=0.7' \
        'FANGE_ENERGY=high' \
    --list SadQuiet \
        'FANGE_MOOD_SAD_SCORE>=0.7' \
        'FANGE_ENERGY=low' \
    --list Danceable \
        'FANGE_DANCEABILITY_SCORE>=0.8' \
    --list LikelyInstrumental \
        'FANGE_VOCAL_SCORE<=0.2' \
        'FANGE_LEVEL>=2' \
    --list LoudButRelaxed \
        'FANGE_ENERGY_MAX_SCORE>=-9' \
        'FANGE_MOOD=relaxed'
```

The last list is a consistency check: tracks labeled `relaxed`
whose measured peak loudness is very high — exactly the kind
of inconsistency that surfaces when listening to a mood
playlist. Correct those in the dialog; your corrections are
never overwritten by the automatic pass.

---

# 7. Mood classifications

These recipes become useful as `FANGE_MOOD` is populated —
by hand, or automatically with `fange-essentia` (see
"Automatic energy and mood analysis" above).

Mood vocabulary is personal and unrestricted.

Examples in this section assume lowercase English labels.

## Individual moods

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Melancholic 'FANGE_MOOD=melancholic' \
    --list Nostalgic 'FANGE_MOOD=nostalgic' \
    --list Dreamlike 'FANGE_MOOD=dreamlike' \
    --list Aggressive 'FANGE_MOOD=aggressive' \
    --list Euphoric 'FANGE_MOOD=euphoric' \
    --list Mysterious 'FANGE_MOOD=mysterious' \
    --list Triumphant 'FANGE_MOOD=triumphant'
```

## Excellent melancholic music

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ExcellentMelancholic \
        'FANGE_LEVEL>=3' \
        'FANGE_MOOD=melancholic'
```

## Melancholic music without understandable voices

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MelancholicNoVoices \
        'FANGE_LEVEL>=2' \
        'FANGE_MOOD=melancholic' \
        'FANGE_VOCAL_BOOL=false'
```

## Several related moods

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Contemplative \
        'FANGE_MOOD=melancholic' OR \
        'FANGE_MOOD=nostalgic' OR \
        'FANGE_MOOD=dreamlike'
```

## Several moods with a common quality threshold

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ExcellentContemplative \
        'FANGE_LEVEL>=3' 'FANGE_MOOD=melancholic' OR \
        'FANGE_LEVEL>=3' 'FANGE_MOOD=nostalgic' OR \
        'FANGE_LEVEL>=3' 'FANGE_MOOD=dreamlike'
```

## Classified music excluding a specific mood

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list NotAggressive \
        'FANGE_LEVEL>=2' \
        'FANGE_MOOD!=aggressive'
```

This excludes music without a mood classification.

## Exclude a mood but permit unknown moods

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list AnythingButAggressive \
        'FANGE_LEVEL>=2' 'FANGE_MOOD!=aggressive' OR \
        'FANGE_LEVEL>=2' '!FANGE_MOOD'
```

## Mood classification backlog

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MoodBacklog \
        '!FANGE_MOOD' \
    --list MoodBacklogGood \
        'FANGE_LEVEL>=2' '!FANGE_MOOD' \
    --list MoodBacklogExcellent \
        'FANGE_LEVEL>=3' '!FANGE_MOOD' \
    --list MoodBacklogBest \
        'FANGE_LEVEL=4' '!FANGE_MOOD'
```

## Future automatic mood review

Assuming FANGE_MOOD_AUTO_CLASS is introduced:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MoodReview \
        'FANGE_MOOD_AUTO_CLASS=review' \
        '!FANGE_MOOD'
```

## Future numerical mood analysis

Assuming corresponding automatic analysis fields exist:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list LikelyMelancholic \
        'FANGE_MOOD_MELANCHOLIC_SCORE>=0.80' \
    --list LikelyEnergetic \
        'FANGE_MOOD_ENERGETIC_SCORE>=0.80'
```

The query engine does not require modification when new personal
metadata fields are introduced.

---

# 8. Energy and context

These recipes assume the following example conventions:

```text
FANGE_ENERGY=low
FANGE_ENERGY=medium
FANGE_ENERGY=high

FANGE_CONTEXT=work
FANGE_CONTEXT=public
FANGE_CONTEXT=exercise
FANGE_CONTEXT=relaxation
FANGE_CONTEXT=appreciation
FANGE_CONTEXT=reading
FANGE_CONTEXT=evening
```

Adapt labels to the vocabulary actually used in the collection.

## Reading

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Reading \
        'FANGE_LEVEL>=2' \
        'FANGE_VOCAL_BOOL=false' \
        'FANGE_ENERGY=low'
```

## Deep concentration

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list DeepConcentration \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false' \
        'FANGE_ENERGY=low' \
        'FANGE_CONTEXT=work'
```

## Exercise

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Exercise \
        'FANGE_LEVEL>=2' \
        'FANGE_ENERGY=high'
```

## Female vocals

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list FemaleVocals \
        'FANGE_LEVEL>=2' \
        'FANGE_GENDER_AUTO_CLASS=female'
```

(Gender tags exist only on vocal-classified tracks; see the
Manual, 5.8b.)

## French vocals

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list FrenchVocals \
        'FANGE_LEVEL>=2' \
        'FANGE_LANGUAGE=fr' \
        'FANGE_VOCAL_BOOL=true'
```

## Walking alone at night

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list NightWalk \
        'FANGE_LEVEL>=3' \
        'FANGE_CONTEXT=public' \
        'FANGE_MOOD=melancholic' OR \
        'FANGE_LEVEL>=3' \
        'FANGE_CONTEXT=public' \
        'FANGE_MOOD=nostalgic'
```

## High-energy music without understandable voices

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list EnergeticNoVoices \
        'FANGE_LEVEL>=2' \
        'FANGE_ENERGY=high' \
        'FANGE_VOCAL_BOOL=false'
```

## Quiet but emotionally intense music

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list QuietIntensity \
        'FANGE_LEVEL>=3' \
        'FANGE_ENERGY=low' \
        'FANGE_MOOD=melancholic'
```

## Context classification backlog

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MissingContext \
        'FANGE_LEVEL>=3' '!FANGE_CONTEXT' \
    --list MissingEnergy \
        'FANGE_LEVEL>=3' '!FANGE_ENERGY'
```

---

# 9. Evaluation history

FANGE_EVALUATED_DATE records the latest evaluation date, not a
complete history of ratings.

Older ratings may share an arbitrary baseline date.

A track returned to Unsorted by removing its level (`fange-tag --playlist ... unset FANGE_LEVEL`) retains its date.

Include a rating-presence condition when selecting currently
evaluated music.

## Evaluated today

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list EvaluatedToday \
        'FANGE_LEVEL?' \
        "FANGE_EVALUATED_DATE=$(date +%F)"
```

## Best discoveries today

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list DiscoveriesToday \
        'FANGE_LEVEL>=3' \
        "FANGE_EVALUATED_DATE=$(date +%F)"
```

## Last seven calendar days

```bash
begin=$(date -d '6 days ago' +%F)
end=$(date +%F)

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list LastSevenDays \
        'FANGE_LEVEL?' \
        "FANGE_EVALUATED_DATE>=$begin" \
        "FANGE_EVALUATED_DATE<=$end"
```

## Excellent music from the last thirty calendar days

```bash
begin=$(date -d '29 days ago' +%F)
end=$(date +%F)

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list RecentDiscoveries \
        'FANGE_LEVEL>=3' \
        "FANGE_EVALUATED_DATE>=$begin" \
        "FANGE_EVALUATED_DATE<=$end"
```

## Current calendar month

```bash
begin=$(date +%Y-%m-01)

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list EvaluatedThisMonth \
        'FANGE_LEVEL?' \
        "FANGE_EVALUATED_DATE>=$begin" \
        "FANGE_EVALUATED_DATE<=$(date +%F)"
```

## Specific calendar year

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Evaluated2025 \
        'FANGE_LEVEL?' \
        'FANGE_EVALUATED_DATE>=2025-01-01' \
        'FANGE_EVALUATED_DATE<=2025-12-31'
```

## Since a chosen baseline date

Replace the example date with the actual baseline date that
was stamped (see the Manual, §5.8).

```bash
baseline="2026-01-01"

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list SinceBaseline \
        'FANGE_LEVEL?' \
        "FANGE_EVALUATED_DATE>$baseline"
```

An exclusive comparison excludes evaluations performed on the
baseline date itself.

## Baseline evaluations only

```bash
baseline="2026-01-01"

fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list BaselineEvaluations \
        'FANGE_LEVEL?' \
        "FANGE_EVALUATED_DATE=$baseline"
```

## Evaluations without dates

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MissingEvaluationDates \
        'FANGE_LEVEL?' \
        '!FANGE_EVALUATED_DATE'
```

---

# 10. Library maintenance selections

These playlists identify eligible music requiring additional work.

For comprehensive integrity inspection, including unreadable files
and invalid values, use fange-audit instead.

## Missing UUIDs

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list MissingIdentity '!FANGE_ID'
```

## Highly rated music without voice analysis

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list ExcellentMissingAnalysis \
        'FANGE_LEVEL>=3' '!FANGE_VOCAL_SCORE'
```

## Highly rated music with incomplete personal classifications

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list IncompleteExcellentMusic \
        'FANGE_LEVEL>=3' '!FANGE_MOOD' OR \
        'FANGE_LEVEL>=3' '!FANGE_CONTEXT' OR \
        'FANGE_LEVEL>=3' '!FANGE_ENERGY' OR \
        'FANGE_LEVEL>=3' '!FANGE_VOCAL_BOOL'
```

## Fully classified excellent music

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list FullyClassifiedExcellent \
        'FANGE_LEVEL>=3' \
        'FANGE_MOOD?' \
        'FANGE_CONTEXT?' \
        'FANGE_ENERGY?' \
        'FANGE_VOCAL_BOOL?'
```

## Music missing every personal classification

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list EntirelyUnclassified \
        '!FANGE_LEVEL' \
        '!FANGE_MOOD' \
        '!FANGE_ENERGY' \
        '!FANGE_CONTEXT' \
        '!FANGE_VOCAL_BOOL'
```

## Preparing a reevaluation selection

For example, identify tracks rated exactly Level 1 before a
particular date:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Reevaluate \
        'FANGE_LEVEL=1' \
        'FANGE_EVALUATED_DATE<2026-01-01'
```

If the selection genuinely warrants reevaluation, remove those ratings:

```bash
fange-tag --playlist "$LISTS/Reevaluate.m3u" unset FANGE_LEVEL
```

Then regenerate the standard playlists:

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12
```

The unsorting operation modifies embedded metadata. The selection
operation itself does not.

---

# 11. Combining recipes efficiently

A single execution can generate arbitrarily many additional playlists
within practical system resource limits.

Prefer one reconstruction with several --list arguments over multiple
independent reconstructions.

## Example: everyday music and analysis selections

```bash
MUSIC="$HOME/Musique"
LISTS="$HOME/.local/share/fange/playlists"

time fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list Vocal \
        'FANGE_VOCAL_BOOL=true' \
    --list NoVoices \
        'FANGE_VOCAL_BOOL=false' \
    --list GoodNoVoices \
        'FANGE_LEVEL>=2' \
        'FANGE_VOCAL_BOOL=false' \
    --list ExcellentNoVoices \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_BOOL=false' \
    --list BestNoVoices \
        'FANGE_LEVEL=4' \
        'FANGE_VOCAL_BOOL=false' \
    --list UnsortedNoVoices \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_BOOL=false' \
    --list UnsortedVocal \
        '!FANGE_LEVEL' \
        'FANGE_VOCAL_BOOL=true' \
    --list VoiceReview \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL' \
    --list ExcellentVoiceReview \
        'FANGE_LEVEL>=3' \
        'FANGE_VOCAL_AUTO_CLASS=review' \
        '!FANGE_VOCAL_BOOL' \
    --list MissingVoiceAnalysis \
        '!FANGE_VOCAL_SCORE' \
    --list MoodBacklog \
        'FANGE_LEVEL>=3' \
        '!FANGE_MOOD' \
    --list RecentDiscoveries \
        'FANGE_LEVEL>=3' \
        "FANGE_EVALUATED_DATE>=$(date -d '29 days ago' +%F)" \
        "FANGE_EVALUATED_DATE<=$(date +%F)"
```

This generates all six standard playlists and twelve additional
selections in one traversal.

The definitions are intentionally supplied through command-line
arguments rather than stored in an obligatory configuration system.

Choose whichever combinations are useful at the time.

---

# 12. Quick reference card

## Quality

```text
FANGE_LEVEL=0         Explicitly retained album filler
FANGE_LEVEL=2         Exactly Level 2
FANGE_LEVEL>=3        Level 3 or 4
FANGE_LEVEL=4         Highest rating
FANGE_LEVEL?          Evaluated
!FANGE_LEVEL          Unevaluated
```

## Voices

```text
FANGE_VOCAL_BOOL=true
FANGE_VOCAL_BOOL=false
!FANGE_VOCAL_BOOL
FANGE_VOCAL_SCORE>=0.75
FANGE_VOCAL_P90_SCORE<0.20
FANGE_VOCAL_SOURCE=vggish
FANGE_VOCAL_AUTO_CLASS=review
```

## Mood and context

```text
FANGE_MOOD=melancholic
FANGE_MOOD=nostalgic
FANGE_ENERGY=high
FANGE_CONTEXT=working
!FANGE_MOOD
!FANGE_ENERGY
!FANGE_CONTEXT
```

## Dates

```text
FANGE_EVALUATED_DATE=2026-01-01
FANGE_EVALUATED_DATE>=2026-01-01
FANGE_EVALUATED_DATE<2026-02-01
FANGE_EVALUATED_DATE?
!FANGE_EVALUATED_DATE
```

## Boolean logic

```text
A B           A AND B
A OR B        A OR B
A B OR C D    (A AND B) OR (C AND D)
```

## Generic recipe

```bash
fange-rebuild "$MUSIC" "$LISTS" --jobs 12 \
    --list PlaylistName \
        'FANGE_LEVEL>=2' \
        'FANGE_VOCAL_BOOL=false' \
        'FANGE_MOOD=nostalgic'
```

The playlist is a disposable selection.

The embedded classifications are the collection.

