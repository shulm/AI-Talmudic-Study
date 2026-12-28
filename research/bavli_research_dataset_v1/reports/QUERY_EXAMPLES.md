# Query examples

Real output from `bavli_v1_c3925a513961`, shortened. All results are unreviewed candidates.

### `python query.py --db RELEASE/bavli_v1.sqlite recommend "Chullin 48a:14" --limit 3`

```json
{
 "query": "צמחים בריאה",
 "results": [
  {
   "ref": "Chullin 55b:3 - Chullin 55b:6",
   "title": "השוואת ריאה וכליה",
   "score": 1.811,
   "reasons": [
    {
     "reason": "shared rare source terms",
     "terms": [
      "בכוליא",
      "מוגלא"
     ],
     "at": [
      "Chullin 55b:3",
      "Chullin 55b:4"
     ]
    },
    {
     "reason": "shared concepts in recorded questions and claims",
     "terms": [
      "בריאה",
      "זכים"
     ],
     "at": [
      "Chullin 55b:4",
      "Chullin 55b:3",
      "Chullin 55b:5"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  },
  {
   "ref": "Bava Metzia 24a:5 - Bava Metzia 24b:11",
   "title": "דברי ר\"ש בן אלעזר ברוב כנענים או ברוב ישראל והמעשיות (נהר בירן, לפנים משורת הדין, גדי ופרגיות)",
   "score": 1.47,
   "reasons": [
    {
     "reason": "shared rare source terms",
     "terms": [
      "בשוקא",
      "בתריה",
      "דגלדאי",
      "הנך"
     ],
     "at": [
      "Bava Metzia 24b:7",
      "Bava Metzia 24b:6",
      "Bava Metzia 24b:8"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  },
  {
   "ref": "Chullin 47b:8 - Chullin 47b:10",
   "title": "אטימות וקול בריאה",
   "score": 1.155,
   "reasons": [
    {
     "reason": "shared concepts in recorded questions and claims",
     "terms": [
      "בריאה",
      "כשרה",
      "מוגלה"
     ],
     "at": [
      "Chullin 47b:8",
      "Chullin 47b:9",
      "Chullin 47b:10"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  }
 ]
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite recommend "Berakhot 26a:5" --limit 3`

```json
{
 "query": "הרחקה מצואה ומבית הכסא לקריאת שמע ולתפילה",
 "results": [
  {
   "ref": "Shabbat 10a:9 - Shabbat 10b:1",
   "title": "תפילה בבית המרחץ",
   "score": 7.079,
   "reasons": [
    {
     "reason": "shared source wording",
     "sample": [
      "בית הכסא שאמרו אעפ שאין",
      "הזמינו לבית הכסא מהו יש"
     ]
    },
    {
     "reason": "shared rare source terms",
     "terms": [
      "בחדתי",
      "הזמינו",
      "הכסא",
      "זימון",
      "צואה",
      "שאמרו"
     ],
     "at": [
      "Shabbat 10a:13",
      "Shabbat 10a:12",
      "Shabbat 10b:1"
     ]
    },
    {
     "reason": "shared concepts in recorded questions and claims",
     "terms": [
      "הכסא",
      "הסתפק",
      "רבינא",
      "תירוץ"
     ],
     "at": [
      "Shabbat 10a:12",
      "Shabbat 10a:13"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  },
  {
   "ref": "Berakhot 23a:9 - Berakhot 23a:15",
   "title": "תפילין בכניסה לבית הכסא: חליצה, השתנה ומקום ההנחה",
   "score": 1.734,
   "reasons": [
    {
     "reason": "shared rare source terms",
     "terms": [
      "הכסא",
      "מרחיק"
     ],
     "at": [
      "Berakhot 23a:9",
      "Berakhot 23a:11",
      "Berakhot 23a:13"
     ]
    },
    {
     "reason": "shared concepts in recorded questions and claims",
     "terms": [
      "הכסא",
      "כסא",
      "רבינא"
     ],
     "at": [
      "Berakhot 23a:9",
      "Berakhot 23a:10",
      "Berakhot 23a:15"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  },
  {
   "ref": "Nedarim 7a:6 - Nedarim 7a:8",
   "title": "Ravina’s nested doubts about designation and abbreviated designation of a privy",
   "score": 1.682,
   "reasons": [
    {
     "reason": "shared rare source terms",
     "terms": [
      "הזמינו",
      "הכסא",
      "זימון",
      "לרבינא"
     ],
     "at": [
      "Nedarim 7a:7",
      "Nedarim 7a:8",
      "Nedarim 7a:6"
     ]
    }
   ],
   "status": "candidate_not_reviewed_parallel"
  }
 ]
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite scholar רב --view positions`

```json
{
 "counts": {
  "records": 1710,
  "occurrences": 1135,
  "leakage_groups": 803
 },
 "transmission": {
  "unknown": 833,
  "absent": 155,
  "present": 722
 },
 "note": "'unknown' means no transmission was recorded or it is unclear; it does not mean direct."
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite scholar "רב יהודה" --view transmitted`

```json
{
 "counts": {
  "records": 1167,
  "occurrences": 646,
  "leakage_groups": 486
 }
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite pair אביי רבא --view discussions`

```json
{
 "counts": {
  "occurrences": 628,
  "leakage_groups": 451
 },
 "first": {
  "ref": "Arakhin 4b:21 - Arakhin 5a:12",
  "title": "Whole-person assessment, dedication distinctions, chronological answer and renewed unresolved head-value inquiry"
 }
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite pair אביי רבא --view disputes`

```json
{
 "counts": {
  "relations": 15,
  "records": 14,
  "occurrences": 13,
  "leakage_groups": 9,
  "with_different_recorded_qualifications": 0
 },
 "first": {
  "relation": "disagrees",
  "relation_raw": "disputes",
  "source": {
   "ref": "Bava Metzia 80a:7",
   "text": "קשה למשאוי תנן — הנפח עצמו כבר הוי תוספת על המשקל.",
   "who": [
    "רבא",
    "סתמא דגמרא"
   ]
  },
  "target": {
   "ref": "Bava Metzia 80a:7",
   "text": "קשה כמשאוי תנן — הנפח נחשב כמשאוי ורק אם מוסיף שלשה קבין חייב.",
   "who": [
    "אביי",
    "סתמא דגמרא"
   ]
  }
 }
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite pair אביי רבא --view opposition`

```json
{
 "counts": {
  "relations": 102,
  "records": 101,
  "occurrences": 88,
  "leakage_groups": 59,
  "with_different_recorded_qualifications": 10
 },
 "first": {
  "relation": "challenges",
  "relation_raw": "contradicts",
  "source": {
   "ref": "Arakhin 15b:26",
   "text": "באומר 'איכא נורא' גלויי מילתא בעלמא הוא, ולא הוי לישנא בישא אלא בדמפיק בלישנא בישא ('היכא משתכח נורא אלא בי פלניא').",
   "who": [
    "אביי",
    "סתמא דגמרא"
   ]
  },
  "target": {
   "ref": "Arakhin 15b:26",
   "text": "היכי דמי לישנא בישא: כגון דאמר 'איכא נורא בי פלניא'.",
   "who": [
    "רבא",
    "סתמא דגמרא"
   ]
  }
 }
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite argument "Chullin 48a:14"`

```json
{
 "questions": [
  {
   "text": "רבה בר בר חנה לשמואל: העלתה הריאה צמחים מהו?",
   "linked_response_recorded": true
  },
  {
   "text": "לא בעי מר אומצא?",
   "linked_response_recorded": true
  }
 ],
 "positions_and_claims": [
  {
   "label": "claim:a1",
   "text": "שמואל: כשרה.",
   "who": [
    "holder_or_speaker: שמואל"
   ]
  },
  {
   "label": "claim:a2",
   "text": "אף אני אומר כן אלא שהתלמידים מזדנזין בדבר בגלל דברי רב מתנא.",
   "who": [
    "holder_or_speaker: רבה בר בר חנה"
   ]
  },
  {
   "label": "position:a3",
   "text": "מלאה מוגלה טרפה, מים זכים כשרה.",
   "who": [
    "holder_or_speaker: רב מתנא"
   ]
  },
  {
   "label": "claim:a4",
   "text": "שמואל: ההיא בכוליא איתמר, ולא בריאה.",
   "who": [
    "holder_or_speaker: שמואל"
   ]
  }
 ],
 "relations": [
  {
   "relation_id": "rel_7fba8f90b4b4fb41c3ec",
   "artifact_id": "art_5b990affa4444fa285ce",
   "type": "answers",
   "raw": "answers",
   "src": "claim:a1",
   "tgt": "question:a0",
   "derivation": "embedded",
   "endpoint_state": "resolved"
  },
  {
   "relation_id": "rel_ec15ab4d9bcf577ee8c3",
   "artifact_id": "art_5b990affa4444fa285ce",
   "type": "answers",
   "raw": "answers",
   "src": "claim:a7",
   "tgt": "question:a6",
   "derivation": "embedded",
   "endpoint_state": "resolved"
  }
 ],
 "relation_accounting": {
  "edge_pass": "abstained",
  "by_derivation": {
   "embedded": 2
  },
  "note": null
 }
}
```

### `python query.py --db RELEASE/bavli_v1.sqlite decisions --scholar רבא --limit 1`

```json
{
 "candidates": 480,
 "eligible": 0,
 "first": {
  "ref": "Eruvin 24b:9",
  "learner_input": {
   "alternatives": [
    {
     "alternative_id": "alt_c1a4d708e23550f31ee1",
     "conditions": [],
     "text": "עבדינן [חכם] לחי לפיתחא דמ[חכם] (ש[חכם] [חכם] לחי מועיל לשביל של כרמים דעלמא), דמגו דמהני [חכם] לחי למ[חכם] מהני נמי ל[חכם]."
    },
    {
     "alternative_id": "alt_cc99970c6155cdb79c6a",
     "conditions": [],
     "text": "ליעביד לחי אפיתחא דשביל של כרמים, דמגו דמהניא לשביל של כרמים מהני נמי ל[חכם]."
    }
   ],
   "question": "ב[חכם] דפום נהרא הפתוחה מצד אחד למ[חכם] ומצד אחד לשביל של כרמים הסליק לגודא דנהרא — היכי נעביד?",
   "question_conditions": []
  },
  "split": "train",
  "exclusion_reasons": [
   "not_admitted",
   "semantically_unreviewed",
   "alternatives_not_verified_as_competing",
   "conditions_unknown_empty_field"
  ]
 }
}
```
