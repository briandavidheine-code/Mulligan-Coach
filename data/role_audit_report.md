# Role Audit Report

Loaded 276 tagged cards.

## Early Mana Access

Count: 7

- **Borough Backup** - 4W - Sorcery
  - Stats: GIH WR: 59.8; # GIH: 23616; OH WR: 57.8; IIH: 1.1
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - oracle_text:

    ```text
    Create two 3/2 white Hero creature tokens with vigilance.
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Undercover Skrull** - 1G - Creature — Skrull Shapeshifter Villain
  - Stats: GIH WR: 59.1; # GIH: 20296; OH WR: 61.9; IIH: 2.4
  - role_tags: ["mana_dork"]
  - role_details: `{"mana_ability": {"early_mana_access": true, "produces": ["any_color"], "raw_text": "{T}: Add one mana of any color.", "scope": "universal_any_color", "timing": "summoning_sick_creature"}}`
  - oracle_text:

    ```text
    As long as there are two or more creature cards in your graveyard, this creature gets +2/+2 and is all creature types.
    {T}: Add one mana of any color.
    ```

- **A.I.M. Scientists** - 3U - Creature — Human Scientist Villain
  - Stats: GIH WR: 58.0; # GIH: 17633; OH WR: 56.3; IIH: 1.8
  - role_tags: ["basic_landcycler", "card_draw", "rummage_or_loot", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}, "smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Roxxon Brutes** - 4B - Creature — Human Berserker Villain
  - Stats: GIH WR: 54.1; # GIH: 13554; OH WR: 51.6; IIH: 1.5
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - oracle_text:

    ```text
    Menace (This creature can't be blocked except by two or more creatures.)
    Whenever you draw your second card each turn, put a +1/+1 counter on target creature.
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Savage Land Dinosaur** - 4GG - Creature — Dinosaur
  - Stats: GIH WR: 54.9; # GIH: 13236; OH WR: 52.9; IIH: -0.5
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - oracle_text:

    ```text
    Trample
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Kree Sentinel** - 4R - Artifact Creature — Kree Robot Villain
  - Stats: GIH WR: 53.6; # GIH: 11000; OH WR: 51.9; IIH: 0.6
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - oracle_text:

    ```text
    Reach
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **The Mind Stone** - 1W - Legendary Artifact — Infinity Stone
  - Stats: GIH WR: 57.1; # GIH: 1609; OH WR: 57.2; IIH: 2.3
  - role_tags: ["mana_rock"]
  - role_details: `{"mana_ability": {"early_mana_access": true, "produces": ["W"], "raw_text": "{T}: Add {W}.", "scope": "color_specific", "timing": "immediate_noncreature_artifact"}}`
  - oracle_text:

    ```text
    Indestructible
    {T}: Add {W}.
    {5}{W}, {T}: Harness The Mind Stone. (Once harnessed, its ∞ ability is active.)
    ∞ — At the beginning of your end step, exile up to one other target nonland permanent you control, then return that card to the battlefield under its owner's control.
    ```

## Contextual / Restricted Mana

Count: 5

- **Hydraulic Helper** - 1U - Artifact Creature — Robot
  - Stats: GIH WR: 55.9; # GIH: 8196; OH WR: 54.9; IIH: 1.7
  - role_tags: ["mana_dork"]
  - role_details: `{"mana_ability": {"early_mana_access": false, "produces": ["U"], "raw_text": "{T}: Add {U}. This mana can't be spent to cast a nonartifact spell.", "restrictions": ["This mana can't be spent to cast a nonartifact spell."], "scope": "artifact_only", "timing": "summoning_sick_creature"}}`
  - scope: artifact_only
  - timing: summoning_sick_creature
  - produces: ["U"]
  - restrictions: ["This mana can't be spent to cast a nonartifact spell."]
  - early_mana_access: False
  - oracle_text:

    ```text
    Defender
    {T}: Add {U}. This mana can't be spent to cast a nonartifact spell.
    ```

- **Dependable Quinjet** - 3 - Artifact — Vehicle
  - Stats: GIH WR: 53.6; # GIH: 6589; OH WR: 52.5; IIH: 1.0
  - role_tags: ["mana_rock"]
  - role_details: `{"mana_ability": {"early_mana_access": false, "produces": ["any_color"], "raw_text": "{T}: Add one mana of any color.", "scope": "universal_any_color", "timing": "immediate_noncreature_artifact"}}`
  - scope: universal_any_color
  - timing: immediate_noncreature_artifact
  - produces: ["any_color"]
  - early_mana_access: False
  - oracle_text:

    ```text
    Flying
    {T}: Add one mana of any color.
    Crew 4 (Tap any number of creatures you control with total power 4 or more: This Vehicle becomes an artifact creature until end of turn.)
    ```

- **Doc Samson, Super Psychiatrist** - 4G - Legendary Creature — Gamma Doctor Hero
  - Stats: GIH WR: 52.6; # GIH: 3399; OH WR: 51.4; IIH: -0.2
  - role_tags: ["mana_dork"]
  - role_details: `{"mana_ability": {"early_mana_access": false, "produces": ["any_color"], "raw_text": "{T}: Add X mana of any one color, where X is Doc Samson's power.", "scope": "universal_variable", "timing": "summoning_sick_creature"}}`
  - scope: universal_variable
  - timing: summoning_sick_creature
  - produces: ["any_color"]
  - early_mana_access: False
  - oracle_text:

    ```text
    If you would put one or more counters on a permanent you control, put that many plus one of each of those kinds of counters on that permanent instead.
    {T}: Add X mana of any one color, where X is Doc Samson's power.
    ```

- **Shang-Chi, Master of Kung Fu** - 1G - Legendary Creature — Human Warrior Hero
  - Stats: GIH WR: 54.6; # GIH: 1102; OH WR: None; IIH: 0.4
  - role_tags: ["mana_dork", "conditional_mana_source"]
  - role_details: `{"conditional_mana": {"raw_text": "{T}: Add two mana of any one color. Spend this mana only to activate abilities of creature sources."}, "mana_ability": {"early_mana_access": false, "raw_text": "{T}: Add two mana of any one color. Spend this mana only to activate abilities of creature sources.", "restrictions": ["Spend this mana only to activate abilities of creature sources."], "scope": "creature_ability_only", "timing": "summoning_sick_creature"}}`
  - scope: creature_ability_only
  - timing: summoning_sick_creature
  - restrictions: ["Spend this mana only to activate abilities of creature sources."]
  - early_mana_access: False
  - oracle_text:

    ```text
    You may activate abilities of creatures you control as though those creatures had haste.
    {T}: Add two mana of any one color. Spend this mana only to activate abilities of creature sources.
    ```

- **Arc Reactor** - 5 - Artifact
  - Stats: GIH WR: None; # GIH: 308; OH WR: None; IIH: None
  - role_tags: ["mana_rock", "cost_reduction"]
  - role_details: `{"mana_ability": {"early_mana_access": false, "produces": ["C", "C", "C"], "raw_text": "{T}: Add {C}{C}{C}.", "scope": "colorless_only", "timing": "enters_tapped"}}`
  - scope: colorless_only
  - timing: enters_tapped
  - produces: ["C", "C", "C"]
  - early_mana_access: False
  - oracle_text:

    ```text
    Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for {1}.)
    This artifact enters tapped.
    {T}: Add {C}{C}{C}.
    ```

## Basic Landcyclers

Count: 5

- **Borough Backup** - 4W - Sorcery
  - Stats: GIH WR: 59.8; # GIH: 23616; OH WR: 57.8; IIH: 1.1
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - basic_landcycling_cost: 2
  - oracle_text:

    ```text
    Create two 3/2 white Hero creature tokens with vigilance.
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **A.I.M. Scientists** - 3U - Creature — Human Scientist Villain
  - Stats: GIH WR: 58.0; # GIH: 17633; OH WR: 56.3; IIH: 1.8
  - role_tags: ["basic_landcycler", "card_draw", "rummage_or_loot", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}, "smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - basic_landcycling_cost: 2
  - oracle_text:

    ```text
    When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Roxxon Brutes** - 4B - Creature — Human Berserker Villain
  - Stats: GIH WR: 54.1; # GIH: 13554; OH WR: 51.6; IIH: 1.5
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - basic_landcycling_cost: 2
  - oracle_text:

    ```text
    Menace (This creature can't be blocked except by two or more creatures.)
    Whenever you draw your second card each turn, put a +1/+1 counter on target creature.
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Savage Land Dinosaur** - 4GG - Creature — Dinosaur
  - Stats: GIH WR: 54.9; # GIH: 13236; OH WR: 52.9; IIH: -0.5
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - basic_landcycling_cost: 2
  - oracle_text:

    ```text
    Trample
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Kree Sentinel** - 4R - Artifact Creature — Kree Robot Villain
  - Stats: GIH WR: 53.6; # GIH: 11000; OH WR: 51.9; IIH: 0.6
  - role_tags: ["basic_landcycler", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}}`
  - basic_landcycling_cost: 2
  - oracle_text:

    ```text
    Reach
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

## Smoothing Cards

Count: 63

- **Hero in Training** - 2W - Creature — Human Hero
  - Stats: GIH WR: 62.6; # GIH: 32518; OH WR: 61.3; IIH: 3.4
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, draw a card. If you control another Hero, you gain 2 life."}}`
  - oracle_text:

    ```text
    When this creature enters, draw a card. If you control another Hero, you gain 2 life.
    ```

- **Trickster's Stratagem** - 3U - Sorcery
  - Stats: GIH WR: 62.0; # GIH: 31097; OH WR: 58.9; IIH: 4.8
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "The owner of target creature an opponent controls puts it into their library second from the top or on the bottom. Then up to one target creature you control connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)"}}`
  - oracle_text:

    ```text
    The owner of target creature an opponent controls puts it into their library second from the top or on the bottom. Then up to one target creature you control connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)
    ```

- **H.E.R.B.I.E. Scout Unit** - 4 - Artifact Creature — Robot Scout
  - Stats: GIH WR: 58.7; # GIH: 22596; OH WR: 57.1; IIH: 2.0
  - role_tags: ["card_draw", "extra_land_or_ramp"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, draw a card, then you may put a land card from your hand onto the battlefield tapped."}}`
  - oracle_text:

    ```text
    Flying
    When this creature enters, draw a card, then you may put a land card from your hand onto the battlefield tapped.
    ```

- **Surveillance Room** - Land - Land
  - Stats: GIH WR: 57.2; # GIH: 20962; OH WR: 56.6; IIH: 1.7
  - role_tags: ["land", "surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    When this land enters, surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
    {T}: Add {C}.
    {1}, {T}: Add one mana of any color.
    ```

- **Hour of Defeat** - 3B - Instant
  - Stats: GIH WR: 56.9; # GIH: 20046; OH WR: 54.0; IIH: 4.3
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Destroy target creature. Surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
    ```

- **Bold Biochemist** - 1U - Creature — Human Scientist
  - Stats: GIH WR: 59.0; # GIH: 19731; OH WR: 57.0; IIH: 1.4
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Power-up — {5}{U}: Put a +1/+1 counter on this creature and draw two cards. (Activate each power-up ability only once. Reduce the cost by its mana cost if it entered this turn.)"}}`
  - oracle_text:

    ```text
    Power-up — {5}{U}: Put a +1/+1 counter on this creature and draw two cards. (Activate each power-up ability only once. Reduce the cost by its mana cost if it entered this turn.)
    ```

- **Red Room Recruit** - 1B - Creature — Human Spy Villain
  - Stats: GIH WR: 55.5; # GIH: 19644; OH WR: 55.1; IIH: 2.0
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    ```

- **A.I.M. Scientists** - 3U - Creature — Human Scientist Villain
  - Stats: GIH WR: 58.0; # GIH: 17633; OH WR: 56.3; IIH: 1.8
  - role_tags: ["basic_landcycler", "card_draw", "rummage_or_loot", "tutor_land"]
  - role_details: `{"basic_landcycling": {"cost": 2, "requires_mana_before_helping": true, "target": "basic land"}, "smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    When this creature enters, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
    ```

- **Futurist Forge** - 1U - Artifact
  - Stats: GIH WR: 59.0; # GIH: 17576; OH WR: 57.1; IIH: 3.3
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When this artifact enters, draw a card."}}`
  - oracle_text:

    ```text
    When this artifact enters, draw a card.
    {3}{U}, Sacrifice this artifact: Draw two cards.
    ```

- **Depower** - 2U - Instant
  - Stats: GIH WR: 57.2; # GIH: 13319; OH WR: 53.8; IIH: 1.6
  - role_tags: ["card_draw", "cost_reduction"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Draw a card."}}`
  - oracle_text:

    ```text
    This spell costs {2} less to cast if it targets an attacking creature.
    Target creature gets -4/-0 until end of turn.
    Draw a card.
    ```

- **Visions of Villainy** - 2B - Instant
  - Stats: GIH WR: 52.9; # GIH: 12853; OH WR: 50.1; IIH: 0.4
  - role_tags: ["card_draw", "cost_reduction"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "You draw two cards and lose 2 life."}}`
  - oracle_text:

    ```text
    This spell costs {1} less to cast if you control a Villain.
    You draw two cards and lose 2 life.
    ```

- **S.H.I.E.L.D. Spy Kit** - W - Artifact — Equipment
  - Stats: GIH WR: 60.1; # GIH: 12517; OH WR: 59.7; IIH: 1.4
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Equipped creature gets +1/+1.
    Whenever equipped creature attacks alone, untap it and scry 1. (Look at the top card of your library. You may put that card on the bottom.)
    Equip {1} ({1}: Attach to target creature you control. Equip only as a sorcery.)
    ```

- **Wakandan Drone Flock** - 3W - Artifact Creature — Robot
  - Stats: GIH WR: 59.2; # GIH: 11433; OH WR: 56.9; IIH: -0.1
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    When this creature enters, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom and the rest on top in any order.)
    ```

- **Agent 13, Sharon Carter** - 2W - Legendary Creature — Human Spy Hero
  - Stats: GIH WR: 60.6; # GIH: 11416; OH WR: 60.7; IIH: 3.1
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever a creature you control attacks alone, investigate. (Create a Clue token. It's an artifact with \"{2}, Sacrifice this token: Draw a card.\")"}}`
  - oracle_text:

    ```text
    Whenever a creature you control attacks alone, investigate. (Create a Clue token. It's an artifact with "{2}, Sacrifice this token: Draw a card.")
    ```

- **Falcon, Winged Wonder** - 4U - Legendary Creature — Human Hero
  - Stats: GIH WR: 61.3; # GIH: 10849; OH WR: 58.3; IIH: 4.2
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    Avian Telepathy — When Falcon enters, create Redwing, a legendary 1/1 blue Bird Scout creature token with flying and "Whenever Redwing attacks, surveil 1." (Look at the top card of your library. You may put it into your graveyard.)
    ```

- **I Am Iron Man** - 2U - Instant
  - Stats: GIH WR: 56.8; # GIH: 9824; OH WR: 54.2; IIH: 2.0
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Draw a card."}}`
  - oracle_text:

    ```text
    Until end of turn, target artifact or creature becomes an artifact creature with base power and toughness 4/4 and gains flying.
    Draw a card.
    ```

- **Agent Maria Hill** - W - Legendary Creature — Human Spy Hero
  - Stats: GIH WR: 61.2; # GIH: 9813; OH WR: 63.8; IIH: 2.8
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever Agent Maria Hill becomes tapped to pay a teamwork cost, put a +1/+1 counter on her and draw a card."}}`
  - oracle_text:

    ```text
    Whenever Agent Maria Hill becomes tapped to pay a teamwork cost, put a +1/+1 counter on her and draw a card.
    ```

- **Madame Masque** - 4B - Legendary Creature — Human Villain
  - Stats: GIH WR: 58.8; # GIH: 9316; OH WR: 56.4; IIH: 6.8
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When Madame Masque enters, she connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    When Madame Masque enters, she connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Whenever you draw your second card each turn, create a 2/1 black Villain creature token with menace. (It can't be blocked except by two or more creatures.)
    ```

- **A.I.M. Synthoids** - 2 - Artifact Creature — Robot Villain
  - Stats: GIH WR: 53.5; # GIH: 9253; OH WR: 51.1; IIH: 0.1
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    When this creature enters, surveil 2. (Look at the top two cards of your library, then put any number of them into your graveyard and the rest on top of your library in any order.)
    ```

- **Avengers Tower** - Land - Land
  - Stats: GIH WR: 61.1; # GIH: 8836; OH WR: 59.6; IIH: 3.0
  - role_tags: ["land", "conditional_mana_source", "library_selection"]
  - role_details: `{"conditional_mana": {"raw_text": "{T}: Add one mana of any color. Spend this mana only to cast a Hero spell or to activate an ability of a Hero source."}}`
  - oracle_text:

    ```text
    {T}: Add {C}.
    {T}: Add one mana of any color. Spend this mana only to cast a Hero spell or to activate an ability of a Hero source.
    {4}, {T}: Look at the top three cards of your library. You may reveal a Hero card from among them and put it into your hand. Put the rest on the bottom of your library in any order.
    ```

- **Kingpin's Enforcers** - 2B - Creature — Human Villain
  - Stats: GIH WR: 53.2; # GIH: 8074; OH WR: 51.1; IIH: 1.8
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "{2}{B}, Sacrifice an artifact or creature: Draw a card."}}`
  - oracle_text:

    ```text
    Lifelink
    {2}{B}, Sacrifice an artifact or creature: Draw a card.
    ```

- **Baxter Building** - Land - Land
  - Stats: GIH WR: 57.8; # GIH: 7928; OH WR: 55.6; IIH: 2.1
  - role_tags: ["land", "conditional_mana_source", "card_draw"]
  - role_details: `{"conditional_mana": {"raw_text": "{4}, {T}: Draw a card. Activate only if you control a creature with toughness 4 or greater."}, "smoothing": {"kind": "card_draw", "raw_text": "{4}, {T}: Draw a card. Activate only if you control a creature with toughness 4 or greater."}}`
  - oracle_text:

    ```text
    {T}: Add {C}.
    {4}, {T}: Add four mana in any combination of colors.
    {4}, {T}: Draw a card. Activate only if you control a creature with toughness 4 or greater.
    ```

- **Political Triumph** - W - Enchantment — Plan
  - Stats: GIH WR: 61.7; # GIH: 7391; OH WR: 66.7; IIH: 3.9
  - role_tags: ["card_draw", "surveil_or_scry"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When the fourth plan counter is put on this enchantment, sacrifice it, draw a card, and put a +1/+1 counter on each creature you control."}}`
  - oracle_text:

    ```text
    Whenever a creature you control enters, scry 1 and put a plan counter on this enchantment.
    When the fourth plan counter is put on this enchantment, sacrifice it, draw a card, and put a +1/+1 counter on each creature you control.
    ```

- **Baron Strucker, HYDRA Overlord** - 2B - Legendary Creature — Human Villain
  - Stats: GIH WR: 56.1; # GIH: 6874; OH WR: 57.4; IIH: 5.0
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever another Villain you control enters, you may have it connive. Do this only once each turn. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)"}}`
  - oracle_text:

    ```text
    Villain spells you cast cost {1} less to cast.
    Whenever another Villain you control enters, you may have it connive. Do this only once each turn. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)
    ```

- **Panther Pounce** - W - Instant
  - Stats: GIH WR: 54.7; # GIH: 6644; OH WR: 51.9; IIH: -0.3
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Target player investigates. Target creature gets +1/+0 and gains flying until end of turn. Untap it. (To investigate, create a Clue token. It's an artifact with \"{2}, Sacrifice this token: Draw a card.\")"}}`
  - oracle_text:

    ```text
    Target player investigates. Target creature gets +1/+0 and gains flying until end of turn. Untap it. (To investigate, create a Clue token. It's an artifact with "{2}, Sacrifice this token: Draw a card.")
    ```

- **K'un-Lun Warrior** - 1R - Creature — Human Warrior Hero
  - Stats: GIH WR: 52.1; # GIH: 6617; OH WR: 53.2; IIH: -1.3
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "When this creature enters, you may sacrifice an artifact or discard a card. If you do, draw a card."}}`
  - oracle_text:

    ```text
    When this creature enters, you may sacrifice an artifact or discard a card. If you do, draw a card.
    ```

- **Villainous Hideout** - Land - Land
  - Stats: GIH WR: 57.4; # GIH: 6378; OH WR: 56.1; IIH: 5.0
  - role_tags: ["land", "conditional_mana_source", "card_draw", "rummage_or_loot"]
  - role_details: `{"conditional_mana": {"raw_text": "{T}: Add one mana of any color. Spend this mana only to cast a Villain spell or to activate an ability of a Villain source."}, "smoothing": {"kind": "card_draw", "raw_text": "{3}, {T}: Target Villain you control connives. Activate only as a sorcery. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)"}}`
  - oracle_text:

    ```text
    {T}: Add {C}.
    {T}: Add one mana of any color. Spend this mana only to cast a Villain spell or to activate an ability of a Villain source.
    {3}, {T}: Target Villain you control connives. Activate only as a sorcery. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)
    ```

- **Iron Lad, Diverging Destiny** - 2U - Legendary Artifact Creature — Human Hero
  - Stats: GIH WR: 55.0; # GIH: 6001; OH WR: 54.3; IIH: 0.6
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "{T}: Reveal the top card of your library. If it's an artifact card, draw a card."}}`
  - oracle_text:

    ```text
    Flying, vigilance
    You may look at the top card of your library any time.
    {T}: Reveal the top card of your library. If it's an artifact card, draw a card.
    ```

- **Kang, Temporal Tyrant** - 2UB - Legendary Creature — Human Villain
  - Stats: GIH WR: 55.3; # GIH: 5930; OH WR: 54.5; IIH: 4.5
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever Kang attacks, he connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    Whenever Kang attacks, he connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Whenever you draw your second card each turn, each opponent loses 1 life and you gain 1 life.
    ```

- **Mister Hyde, Monster Within** - 2G - Legendary Creature — Human Villain
  - Stats: GIH WR: 54.8; # GIH: 5820; OH WR: 54.3; IIH: 0.1
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "• Remove a counter from a creature you control. If you do, draw a card."}}`
  - oracle_text:

    ```text
    At the beginning of your upkeep, choose one —
    • Put a +1/+1 counter on Mister Hyde.
    • Remove a counter from a creature you control. If you do, draw a card.
    ```

- **Colleen Wing, Street Samurai** - 1W - Legendary Creature — Human Samurai Hero
  - Stats: GIH WR: 55.6; # GIH: 5394; OH WR: 57.3; IIH: -0.4
  - role_tags: ["surveil_or_scry"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Whenever you cast a spell that targets a creature you control, put a +1/+1 counter on Colleen Wing. Scry 1. (Look at the top card of your library. You may put that card on the bottom.)
    ```

- **Leader, Super-Genius** - 2UU - Legendary Creature — Gamma Scientist Villain
  - Stats: GIH WR: 69.0; # GIH: 5307; OH WR: 69.7; IIH: 15.6
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "If a creature you control would connive, instead you draw a card, then that creature connives."}}`
  - oracle_text:

    ```text
    If a creature you control would connive, instead you draw a card, then that creature connives.
    At the beginning of combat on your turn, target creature you control connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)
    ```

- **Iron Man, Master of Machines** - 2UR - Legendary Artifact Creature — Human Hero
  - Stats: GIH WR: 55.9; # GIH: 4938; OH WR: 54.9; IIH: 3.0
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever Iron Man attacks, if an artifact entered the battlefield under your control this turn, draw a card."}}`
  - oracle_text:

    ```text
    Flying, vigilance
    Iron Man gets +1/+0 for each other artifact you control.
    Whenever Iron Man attacks, if an artifact entered the battlefield under your control this turn, draw a card.
    ```

- **Attuma, Atlantean Warlord** - 2UU - Legendary Creature — Merfolk Warrior Villain
  - Stats: GIH WR: 56.5; # GIH: 4529; OH WR: 58.1; IIH: 1.7
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more Merfolk you control attack a player, draw a card."}}`
  - oracle_text:

    ```text
    Other Merfolk you control get +1/+1.
    Whenever one or more Merfolk you control attack a player, draw a card.
    ```

- **Viv Vision, Teen Synthezoid** - 3 - Legendary Artifact Creature — Robot Hero
  - Stats: GIH WR: 53.6; # GIH: 4471; OH WR: 51.6; IIH: -0.6
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Cybernetic Senses — Whenever Viv Vision attacks, draw a card if her power is 4 or greater."}}`
  - oracle_text:

    ```text
    Flying
    Cybernetic Senses — Whenever Viv Vision attacks, draw a card if her power is 4 or greater.
    Power-up — {7}: Put two +1/+1 counters on Viv Vision. (Activate each power-up ability only once. Reduce the cost by her mana cost if she entered this turn.)
    ```

- **Robot Domination** - 3B - Enchantment — Plan
  - Stats: GIH WR: 48.9; # GIH: 4403; OH WR: 47.8; IIH: -2.9
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more creature cards are put into your graveyard from anywhere, you draw a card, lose 1 life, and put a plan counter on this enchantment."}}`
  - oracle_text:

    ```text
    Whenever one or more creature cards are put into your graveyard from anywhere, you draw a card, lose 1 life, and put a plan counter on this enchantment.
    When the third plan counter is put on this enchantment, sacrifice it and create three 2/2 colorless Robot Villain artifact creature tokens.
    ```

- **The Mighty Thor, Jane Foster** - 1WU - Legendary Creature — Human God Hero
  - Stats: GIH WR: 62.9; # GIH: 4391; OH WR: 64.4; IIH: 5.8
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever an Equipment you control enters, draw a card."}}`
  - oracle_text:

    ```text
    Flying
    Whenever The Mighty Thor attacks, exile up to one target nontoken artifact or creature, then return that card to the battlefield tapped under its owner's control.
    Whenever an Equipment you control enters, draw a card.
    ```

- **Misty Knight, Hero for Hire** - 1R - Legendary Creature — Human Detective Hero
  - Stats: GIH WR: 53.4; # GIH: 4302; OH WR: 55.7; IIH: -1.8
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "{2}, {T}, Discard a card: Draw a card for each card you've discarded this turn."}}`
  - oracle_text:

    ```text
    {2}, {T}, Discard a card: Draw a card for each card you've discarded this turn.
    ```

- **The Vision** - 4 - Legendary Artifact Creature — Robot Hero
  - Stats: GIH WR: 60.8; # GIH: 4277; OH WR: 60.0; IIH: 5.6
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "• Technopathy — Draw a card."}}`
  - oracle_text:

    ```text
    Flying, vigilance
    Whenever you cast a noncreature spell, choose one that hasn't been chosen this turn —
    • Solar Beam — The Vision gains double strike until end of turn.
    • Density Control — The Vision gains indestructible until end of turn.
    • Technopathy — Draw a card.
    ```

- **Loki, God of Mischief** - 1U - Legendary Creature — God Sorcerer Villain
  - Stats: GIH WR: 58.8; # GIH: 3797; OH WR: 59.1; IIH: 3.0
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever a player or permanent becomes the target of an ability you control, draw a card. This ability triggers only once each turn."}}`
  - oracle_text:

    ```text
    Whenever a player or permanent becomes the target of an ability you control, draw a card. This ability triggers only once each turn.
    ```

- **Swordsman, Sharp Scoundrel** - 1B - Legendary Creature — Human Hero Villain
  - Stats: GIH WR: 53.9; # GIH: 3680; OH WR: 54.8; IIH: 2.0
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever an equipped creature you control attacks, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)"}}`
  - oracle_text:

    ```text
    Whenever another Villain you control enters, attach up to one target Equipment you control to target creature you control.
    Whenever an equipped creature you control attacks, it connives. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on that creature.)
    ```

- **Origin of the Avengers** - 1W - Enchantment — Saga
  - Stats: GIH WR: 58.0; # GIH: 3666; OH WR: 58.9; IIH: 2.6
  - role_tags: ["card_draw", "surveil_or_scry"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)"}}`
  - oracle_text:

    ```text
    (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
    I — Scry 2.
    II — You may put a Hero creature card with mana value 3 or less from your hand onto the battlefield. If you don't, draw a card.
    III — Put a +1/+1 counter on each creature you control.
    ```

- **Vision of Love** - 1R - Instant
  - Stats: GIH WR: 49.6; # GIH: 3590; OH WR: 47.1; IIH: -0.3
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "You may sacrifice an artifact or discard a card. If you do, draw two cards."}}`
  - oracle_text:

    ```text
    You may sacrifice an artifact or discard a card. If you do, draw two cards.
    ```

- **Mister Fantastic, Reed Richards** - 3U - Legendary Creature — Human Scientist Hero
  - Stats: GIH WR: 53.3; # GIH: 3515; OH WR: 52.1; IIH: -1.2
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more tokens you control enter, you may draw a card."}}`
  - oracle_text:

    ```text
    Reach
    Whenever one or more tokens you control enter, you may draw a card.
    ```

- **Beast, Erudite Aerialist** - 3G/U - Legendary Creature — Mutant Scientist Hero
  - Stats: GIH WR: 51.1; # GIH: 3397; OH WR: 49.5; IIH: -1.2
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever Beast deals combat damage to a player, draw a card."}}`
  - oracle_text:

    ```text
    As long as you've put one or more +1/+1 counters on Beast this turn, he has flying.
    Whenever Beast deals combat damage to a player, draw a card.
    ```

- **Human Torch, Johnny Storm** - 2R - Legendary Creature — Human Hero
  - Stats: GIH WR: 53.3; # GIH: 3349; OH WR: 50.9; IIH: 0.1
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever you draw a card, if you control another Hero, Human Torch deals 1 damage to target opponent."}}`
  - oracle_text:

    ```text
    Flying
    Whenever you draw a card, if you control another Hero, Human Torch deals 1 damage to target opponent.
    Power-up — {6}{R}: Put three +1/+1 counters on Human Torch. (Activate each power-up ability only once. Reduce the cost by his mana cost if he entered this turn.)
    ```

- **The Ruinous Wrecking Crew** - XBR - Legendary Creature — Human Villain
  - Stats: GIH WR: 61.6; # GIH: 3042; OH WR: 60.6; IIH: 12.4
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "• Discard a card, then draw a card."}}`
  - oracle_text:

    ```text
    The Ruinous Wrecking Crew enters with X +1/+1 counters on it.
    When The Ruinous Wrecking Crew enters, choose up to X —
    • Discard a card, then draw a card.
    • Target opponent loses 2 life.
    • Destroy target token.
    • Each player sacrifices a creature of their choice.
    ```

- **Pym Particles** - U - Sorcery
  - Stats: GIH WR: 52.0; # GIH: 2973; OH WR: 45.9; IIH: -0.5
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Draw a card."}}`
  - oracle_text:

    ```text
    Target creature gains vigilance until end of turn and can't be blocked this turn.
    Draw a card.
    ```

- **Thirst for Knowledge** - 2U - Instant
  - Stats: GIH WR: 50.9; # GIH: 2915; OH WR: 46.5; IIH: -1.0
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Draw three cards. Then discard two cards unless you discard an artifact card."}}`
  - oracle_text:

    ```text
    Draw three cards. Then discard two cards unless you discard an artifact card.
    ```

- **Hawkeye, Master Marksman** - 1R - Legendary Creature — Human Archer Hero
  - Stats: GIH WR: 59.1; # GIH: 2856; OH WR: 59.0; IIH: 6.7
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "• Boomerang — Discard a card, then draw a card."}}`
  - oracle_text:

    ```text
    First strike, reach
    Trick Arrows — Whenever Hawkeye becomes tapped, you may pay {1} up to three times. When you do, choose up to that many.
    • Net — Target creature can't block this turn.
    • Explosive — Hawkeye deals 2 damage to target player.
    • Boomerang — Discard a card, then draw a card.
    ```

- **Moon Girl and Devil Dinosaur** - 1GU - Legendary Creature — Human Dinosaur Hero
  - Stats: GIH WR: 54.4; # GIH: 2478; OH WR: 55.9; IIH: -0.8
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever you draw your second card each turn, until end of turn, Moon Girl and Devil Dinosaur's base power and toughness become 6/6 and they gain trample."}}`
  - oracle_text:

    ```text
    Whenever you draw your second card each turn, until end of turn, Moon Girl and Devil Dinosaur's base power and toughness become 6/6 and they gain trample.
    Whenever an artifact you control enters, draw a card. This ability triggers only once each turn.
    ```

- **The Astonishing Ant-Man** - GU - Legendary Creature — Human Scientist Hero
  - Stats: GIH WR: 57.5; # GIH: 2306; OH WR: 60.4; IIH: 4.5
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever you draw a card, put a +1/+1 counter on The Astonishing Ant-Man."}}`
  - oracle_text:

    ```text
    Whenever you draw a card, put a +1/+1 counter on The Astonishing Ant-Man.
    {2}{G}, {T}, Remove any number of +1/+1 counters from The Astonishing Ant-Man: Create that many 1/1 green Insect creature tokens.
    ```

- **King T'Challa** - 1WU - Legendary Creature — Human Noble Hero
  - Stats: GIH WR: 61.9; # GIH: 2197; OH WR: 61.8; IIH: 6.5
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever a player draws their second card each turn, you draw a card."}}`
  - oracle_text:

    ```text
    Flash
    Whenever a player draws their second card each turn, you draw a card.
    {4}{W}{U}: Transform King T'Challa. Activate only as a sorcery.
    ```

- **Ms. Marvel, Kamala Khan** - 2U - Legendary Creature — Mutant Inhuman Hero
  - Stats: GIH WR: 56.6; # GIH: 2117; OH WR: 57.1; IIH: 1.5
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Embiggen Fist — Whenever you cast a spell that targets a creature you control, draw a card. Until end of turn, Ms. Marvel gains \"Ms. Marvel's base power is equal to the number of cards in your hand.\""}}`
  - oracle_text:

    ```text
    Vigilance, reach
    You have no maximum hand size.
    Embiggen Fist — Whenever you cast a spell that targets a creature you control, draw a card. Until end of turn, Ms. Marvel gains "Ms. Marvel's base power is equal to the number of cards in your hand."
    ```

- **Rewrite History** - 2U - Enchantment — Plan
  - Stats: GIH WR: 48.9; # GIH: 2063; OH WR: 45.4; IIH: -3.7
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more creatures you control become tapped, draw a card, then discard a card and put a plan counter on this enchantment."}}`
  - oracle_text:

    ```text
    Whenever one or more creatures you control become tapped, draw a card, then discard a card and put a plan counter on this enchantment.
    When the fourth plan counter is put on this enchantment, sacrifice it. When you do, return up to two target instant and/or sorcery cards from your graveyard to your hand.
    ```

- **Avengers Assemble!** - 4W - Enchantment
  - Stats: GIH WR: 65.7; # GIH: 1976; OH WR: 67.1; IIH: 9.5
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "At the beginning of each end step, if you attacked with a Hero this turn or a Hero entered the battlefield under your control this turn, draw a card."}}`
  - oracle_text:

    ```text
    Flash
    Heroes you control get +2/+2.
    At the beginning of each end step, if you attacked with a Hero this turn or a Hero entered the battlefield under your control this turn, draw a card.
    ```

- **Doctor Doom** - 4BB - Legendary Creature — Human Scientist Villain
  - Stats: GIH WR: 65.9; # GIH: 1906; OH WR: 66.2; IIH: 13.1
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "At the beginning of your end step, you draw a card and lose 1 life."}}`
  - oracle_text:

    ```text
    When Doctor Doom enters, create two 3/3 colorless Robot Villain artifact creature tokens named Doombot.
    As long as you control an artifact creature or a Plan, Doctor Doom has indestructible.
    At the beginning of your end step, you draw a card and lose 1 life.
    ```

- **Tony Stark** - 1U - Legendary Creature — Human Artificer Hero
  - Stats: GIH WR: 61.2; # GIH: 1851; OH WR: 60.4; IIH: 8.0
  - role_tags: ["library_selection"]
  - role_details: `{}`
  - oracle_text:

    ```text
    {1}, {T}: Look at the top four cards of your library. You may reveal an artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
    {4}{U}{R}: Transform Tony Stark. Activate only as a sorcery.
    ```

- **Bruce Banner** - U - Legendary Creature — Human Scientist Hero
  - Stats: GIH WR: 63.0; # GIH: 1843; OH WR: 63.3; IIH: 8.1
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"earliest_relevant_turn": 2, "kind": "activated_draw_engine", "opening_hand_note": "Can draw 1 on turn 2 if cast on turn 1 and two mana is available.", "requires_surviving": true, "requires_tap": true, "timing": "early_if_cast_turn_1"}}`
  - oracle_text:

    ```text
    {X}{X}, {T}: Draw X cards. Activate only as a sorcery.
    {2}{R}{R}{G}{G}: Transform Bruce Banner. Activate only as a sorcery.
    ```

- **M.O.D.O.K.** - 3BB - Legendary Artifact Creature — Villain
  - Stats: GIH WR: 64.7; # GIH: 1822; OH WR: 62.6; IIH: 13.8
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Mental Organism — Pay 3 life: M.O.D.O.K. connives. Activate only during your turn. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)"}}`
  - oracle_text:

    ```text
    Flying, lifelink
    Mental Organism — Pay 3 life: M.O.D.O.K. connives. Activate only during your turn. (Draw a card, then discard a card. If you discarded a nonland card, put a +1/+1 counter on this creature.)
    Designed Only for Killing — Creatures your opponents control get -1/-1.
    ```

- **Baron Helmut Zemo** - BBB - Legendary Creature — Human Noble Villain
  - Stats: GIH WR: 50.2; # GIH: 1256; OH WR: None; IIH: 1.7
  - role_tags: ["conditional_mana_source", "rummage_or_loot"]
  - role_details: `{"conditional_mana": {"raw_text": "Boast — Exile any number of black cards from your graveyard with fifteen or more black mana symbols among their mana costs: Copy those exiled cards. You may cast up to three of the copies without paying their mana costs. (Activate only if this creature attacked this turn and only once each turn.)"}}`
  - oracle_text:

    ```text
    Whenever you cast a black spell from your hand, Baron Helmut Zemo connives.
    Boast — Exile any number of black cards from your graveyard with fifteen or more black mana symbols among their mana costs: Copy those exiled cards. You may cast up to three of the copies without paying their mana costs. (Activate only if this creature attacked this turn and only once each turn.)
    ```

- **Armor Wars** - 2UR - Enchantment — Saga
  - Stats: GIH WR: 48.4; # GIH: 1145; OH WR: None; IIH: -1.4
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)"}}`
  - oracle_text:

    ```text
    (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
    I — You may draw a card for each artifact you control. If you do, each opponent draws a card.
    II — Artifact spells you cast this turn cost {1} less to cast.
    III — This Saga deals X damage to target opponent, where X is the greatest mana value among artifacts you control.
    ```

- **Hex Magic** - 2R - Sorcery — Arcane
  - Stats: GIH WR: 45.8; # GIH: 706; OH WR: None; IIH: -3.8
  - role_tags: ["card_draw", "hand_reload"]
  - role_details: `{"smoothing": {"better_with_more_cards_in_hand": true, "kind": "hand_reload", "opening_hand_note": "Can bail out a poor hand after reaching 3 mana, but does not fix missing early lands before then.", "requires_mana": 3, "timing": "turn_3_plus"}}`
  - oracle_text:

    ```text
    Exile all the cards from your hand, then draw that many cards. Until the end of your next turn, you may play cards exiled this way.
    ```

## Suspicious / Needs Review

Count: 0

No cards found.

## Known Context / Future Tags

Count: 2

- **The Masters of Evil** - 5B - Legendary Creature — Human Villain
  - Stats: GIH WR: 53.5; # GIH: 6075; OH WR: 48.5; IIH: 2.9
  - role_tags: []
  - role_details: `{}`
  - note: Plan tutor / archetype context; not current opening-hand smoothing.
  - oracle_text:

    ```text
    Other Villains you control get +2/+1.
    {1}{B}, Discard this card: Search your library for a Plan card, reveal it, put it into your hand, then shuffle.
    ```

- **Vision Quest** - XUR - Sorcery
  - Stats: GIH WR: 62.4; # GIH: 2943; OH WR: 59.2; IIH: 8.0
  - role_tags: []
  - role_details: `{}`
  - note: Artifact-creature tutor / buildaround context; not current opening-hand smoothing.
  - oracle_text:

    ```text
    Search your library and/or graveyard for an artifact creature card with mana value X or less and put it onto the battlefield with X additional +1/+1 counters on it. If X is 4 or greater, it gains haste until end of turn. If you search your library this way, shuffle.
    ```

## High-Impact Untagged Cards

Count: 32

- **S.H.I.E.L.D. Deployment Drone** - 2U - Artifact Creature — Robot
  - Stats: GIH WR: 60.8; # GIH: 32856; OH WR: 59.8; IIH: 3.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    When this creature enters, create a 1/1 white Soldier creature token.
    ```

- **We Say Thee Nay!** - 1U - Instant — Arcane
  - Stats: GIH WR: 60.4; # GIH: 27988; OH WR: 59.9; IIH: 3.3
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Teamwork 2 (As an additional cost to cast this spell, you may tap any number of creatures you control with total power 2 or more.)
    Counter target spell unless its controller pays {2}. Counter that spell unless its controller pays {4} instead if this spell was cast using teamwork.
    ```

- **Web Up** - 2W - Enchantment
  - Stats: GIH WR: 61.4; # GIH: 27318; OH WR: 59.0; IIH: 3.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    When this enchantment enters, exile target nonland permanent an opponent controls until this enchantment leaves the battlefield.
    ```

- **Murdock's Crusade** - 1W - Sorcery
  - Stats: GIH WR: 61.3; # GIH: 21735; OH WR: 58.8; IIH: 3.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Teamwork 4 (As an additional cost to cast this spell, you may tap any number of creatures you control with total power 4 or more.)
    Choose one. If this spell was cast using teamwork, choose both instead.
    • Street Justice — Exile target creature with toughness 4 or greater.
    • Legal Justice — Exile target enchantment with mana value 4 or greater.
    ```

- **Justice, Vance Astrovik** - 2U - Legendary Creature — Mutant Hero
  - Stats: GIH WR: 65.0; # GIH: 14090; OH WR: 62.6; IIH: 7.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    When Justice enters, return up to one target nonland, nontoken permanent to its owner's hand.
    Whenever another nonland permanent you control is returned to its owner's hand, put a +1/+1 counter on Justice.
    ```

- **Spider-Woman, Secret Agent** - 3W/U - Legendary Creature — Spider Human Spy Hero
  - Stats: GIH WR: 60.4; # GIH: 11206; OH WR: 56.7; IIH: 2.7
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flash
    When Spider-Woman enters, tap target creature an opponent controls. That creature can't become untapped for as long as you control Spider-Woman.
    ```

- **Okoye, Dora Milaje Leader** - 3W - Legendary Creature — Human Warrior Hero
  - Stats: GIH WR: 60.2; # GIH: 10147; OH WR: 59.2; IIH: 2.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    When Okoye enters, create two 1/1 white Soldier creature tokens.
    Attacking creature tokens you control have first strike.
    ```

- **Stature, Size Shifter** - U - Legendary Creature — Human Hero
  - Stats: GIH WR: 60.9; # GIH: 9166; OH WR: 61.6; IIH: 3.8
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Stature can't be blocked if her power is 1 or less.
    Power-up — {X}{U}{U}: Put X +1/+1 counters on Stature. (Activate each power-up ability only once. Reduce the cost by her mana cost if she entered this turn.)
    ```

- **Killmonger, Scourge of Wakanda** - 2BG - Legendary Creature — Human Mercenary Villain
  - Stats: GIH WR: 61.1; # GIH: 7961; OH WR: 59.3; IIH: 7.3
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    When Killmonger enters, you may sacrifice another creature. When you do, destroy target nonland permanent an opponent controls.
    As long as there are two or more creature cards in your graveyard, Killmonger gets +2/+1.
    ```

- **She-Hulk, Jade Defender** - 3G - Legendary Creature — Gamma Hero
  - Stats: GIH WR: 60.9; # GIH: 7602; OH WR: 58.3; IIH: 4.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Reach, trample
    Power-up — {4}{G}{G}: Destroy up to one target artifact or enchantment. Put a +1/+1 counter on She-Hulk. (Activate each power-up ability only once. Reduce the cost by her mana cost if she entered this turn.)
    ```

- **The Wondrous Wasp** - 1U - Legendary Creature — Human Hero
  - Stats: GIH WR: 64.5; # GIH: 4783; OH WR: 64.8; IIH: 8.5
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flash
    Flying
    Wasp's Sting — When The Wondrous Wasp enters, tap up to one target creature. It loses all abilities for as long as The Wondrous Wasp remains on the battlefield.
    ```

- **The Super Hero Civil War** - 3RW - Enchantment — Saga
  - Stats: GIH WR: 70.5; # GIH: 4572; OH WR: 68.2; IIH: 16.8
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
    I — Gain control of up to two target creatures with total mana value 6 or less for as long as this Saga remains on the battlefield.
    II — Creatures you control get +1/+1 and gain vigilance until end of turn.
    III — Target creature you control fights up to one other target creature.
    ```

- **Agent Phil Coulson** - 1W - Legendary Creature — Human Spy Hero
  - Stats: GIH WR: 66.2; # GIH: 4459; OH WR: 70.1; IIH: 11.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Vigilance
    {T}: Put a +1/+1 counter on each other Hero you control.
    ```

- **Captain America, Wings of Freedom** - 2W - Legendary Creature — Human Soldier Hero
  - Stats: GIH WR: 62.9; # GIH: 4368; OH WR: 64.8; IIH: 4.7
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying, first strike, ward {1}
    Whenever Captain America attacks, each other Hero you control gets +X/+X until end of turn, where X is Captain America's toughness.
    ```

- **Secret Invasion** - 1UU - Enchantment — Aura
  - Stats: GIH WR: 60.3; # GIH: 4079; OH WR: 56.0; IIH: 4.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Enchant creature you control
    When this Aura enters, exile up to one target creature other than enchanted creature until this Aura leaves the battlefield. Enchanted creature becomes a copy of that creature until this Aura leaves the battlefield.
    Enchanted creature has ward {2}.
    ```

- **Elektra, Daughter of the Hand** - 2BB - Legendary Creature — Human Ninja Villain
  - Stats: GIH WR: 62.3; # GIH: 3772; OH WR: 62.2; IIH: 9.5
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Sneak {1}{B}{B} (You may cast this spell for {1}{B}{B} if you also return an unblocked attacker you control to hand during the declare blockers step. She enters tapped and attacking.)
    When Elektra enters, destroy target creature an opponent controls with power 3 or less.
    ```

- **Storm, Windrider** - 1GWW - Legendary Creature — Mutant Hero
  - Stats: GIH WR: 61.7; # GIH: 3399; OH WR: 60.2; IIH: 6.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    Creatures with flying can't attack you or block creatures you control.
    Whenever you cast a spell that targets one or more creatures, those creatures gain flying until end of turn.
    ```

- **Cloak and Dagger, Entwined** - 1WB - Legendary Creature — Human Hero
  - Stats: GIH WR: 62.7; # GIH: 3286; OH WR: 62.1; IIH: 7.7
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Deathtouch, lifelink
    When Cloak and Dagger enter, choose target opponent and up to one target creature they control. They reveal their hand. You may exile a nonland card from their hand or the chosen creature until Cloak and Dagger leave the battlefield.
    ```

- **The Unbeatable Squirrel Girl** - 1GGG - Legendary Creature — Squirrel Human Hero
  - Stats: GIH WR: 60.6; # GIH: 3255; OH WR: 59.7; IIH: 5.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Do You Like Squirrels? — Whenever The Unbeatable Squirrel Girl enters or attacks, create a 1/1 green Squirrel creature token.
    I LOVE Squirrels! — {1}{G}{G}{G}: Create X 1/1 green Squirrel creature tokens, where X is the number of Squirrels you control.
    ```

- **Vision Quest** - XUR - Sorcery
  - Stats: GIH WR: 62.4; # GIH: 2943; OH WR: 59.2; IIH: 8.0
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Search your library and/or graveyard for an artifact creature card with mana value X or less and put it onto the battlefield with X additional +1/+1 counters on it. If X is 4 or greater, it gains haste until end of turn. If you search your library this way, shuffle.
    ```

- **Wolverine, Fierce Fighter** - 2RG - Legendary Creature — Mutant Berserker Hero
  - Stats: GIH WR: 63.3; # GIH: 2837; OH WR: 62.0; IIH: 9.8
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Haste
    When Wolverine enters, he fights up to one other target creature.
    If damage would be dealt to Wolverine, instead that damage is dealt, but all other damage already dealt to him is healed.
    ```

- **Absorbing Man** - 1GU - Legendary Creature — Human Villain
  - Stats: GIH WR: 61.0; # GIH: 2733; OH WR: 61.6; IIH: 6.8
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Vigilance
    At the beginning of your first main phase, until your next turn, Absorbing Man becomes a copy of up to one target artifact, non-Aura enchantment, or land, except his name is Absorbing Man, he's a legendary 4/4 Human Villain creature in addition to his other types, and he has vigilance.
    ```

- **Captain Marvel, Earth's Protector** - 3WW - Legendary Creature — Human Kree Hero
  - Stats: GIH WR: 70.7; # GIH: 2296; OH WR: 68.2; IIH: 14.8
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flash
    Flying, lifelink
    Power-up — {5}{W}{W}: Put a +1/+1 counter and an indestructible counter on Captain Marvel. (Activate each power-up ability only once. Reduce the cost by her mana cost if she entered this turn.)
    ```

- **Winter Soldier, Icy Assassin** - WB - Legendary Creature — Human Assassin Villain
  - Stats: GIH WR: 61.0; # GIH: 2104; OH WR: 62.4; IIH: 9.0
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Vigilance, menace
    Winter Soldier gets +2/+0 for each Equipment attached to him.
    {3}{W}{B}: Return this card from your graveyard to the battlefield with a finality counter on him. Then you may attach an Equipment you control to him. (If a creature with a finality counter on it would die, exile it instead.)
    ```

- **Monica Rambeau** - 2W - Legendary Creature — Human Hero
  - Stats: GIH WR: 64.1; # GIH: 2092; OH WR: 62.6; IIH: 8.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying, prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
    {2}{R}{W}{W}: Transform Monica Rambeau. Activate only as a sorcery.
    ```

- **Jennifer Walters** - 1W - Legendary Creature — Human Advisor Hero
  - Stats: GIH WR: 65.1; # GIH: 2003; OH WR: 64.8; IIH: 8.0
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Your opponents can't cast spells during your turn.
    {3}{G}{W}{W}: Transform Jennifer Walters. Activate only as a sorcery.
    ```

- **Kang the Conqueror** - 2UU - Legendary Creature — Human Villain
  - Stats: GIH WR: 60.3; # GIH: 1988; OH WR: 58.5; IIH: 5.6
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    Power-up — {5}{U}{U}{U}: Put a +1/+1 counter on Kang. Take an extra turn after this one. During that turn, power-up abilities can't be activated. (Activate each power-up ability only once. Reduce the cost by his mana cost if he entered this turn.)
    ```

- **Cosmic Cube** - 5 - Artifact
  - Stats: GIH WR: 60.7; # GIH: 1943; OH WR: 58.0; IIH: 6.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Ward {2}
    Whenever you attack, look at the top six cards of your library. You may cast a spell from among them with mana value less than or equal to the greatest power among attacking creatures you control without paying its mana cost. Put the rest on the bottom of your library in a random order.
    ```

- **Captain America, Super-Soldier** - 1WW - Legendary Creature — Human Soldier Hero
  - Stats: GIH WR: 61.4; # GIH: 1922; OH WR: 59.7; IIH: 6.1
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    First strike
    Captain America enters with a shield counter on him. (If he would be dealt damage or destroyed, remove a shield counter from him instead.)
    As long as Captain America has a shield counter on him, you and other Heroes you control have hexproof.
    ```

- **The Coming of Galactus** - 2BBG - Enchantment — Saga
  - Stats: GIH WR: 63.5; # GIH: 1720; OH WR: 62.6; IIH: 12.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    (As this Saga enters and after your draw step, add a lore counter. Sacrifice after IV.)
    I — Destroy up to one target nonland permanent.
    II, III — Each opponent loses 2 life.
    IV — Create Galactus, a legendary 16/16 black Elder Alien creature token with flying, trample, and "Whenever Galactus attacks, destroy target land."
    ```

- **Thor, God of Thunder** - 3RR - Legendary Creature — God Warrior Hero
  - Stats: GIH WR: 62.5; # GIH: 1595; OH WR: 59.8; IIH: 11.9
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    Flying
    When Thor enters, exile target Equipment, instant, or sorcery card from your graveyard. Until the end of your next turn, you may play that card.
    Whenever you cast a noncreature spell, Thor deals damage equal to that spell's mana value to any target.
    ```

- **Mjölnir, Hammer of Thor** - 3R - Legendary Artifact — Equipment
  - Stats: GIH WR: 61.3; # GIH: 1589; OH WR: 58.1; IIH: 8.4
  - role_tags: []
  - role_details: `{}`
  - oracle_text:

    ```text
    When Mjölnir enters, it deals 4 damage to up to one target creature.
    Double all damage equipped creature would deal.
    Equip worthy {1} (A creature is worthy if it's a legendary non-Villain that's red and/or white.)
    {2}{R}, Discard this card: It deals 2 damage to each creature.
    ```

## Low-Stat Tagged Cards

Count: 5

- **Robot Domination** - 3B - Enchantment — Plan
  - Stats: GIH WR: 48.9; # GIH: 4403; OH WR: 47.8; IIH: -2.9
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more creature cards are put into your graveyard from anywhere, you draw a card, lose 1 life, and put a plan counter on this enchantment."}}`
  - oracle_text:

    ```text
    Whenever one or more creature cards are put into your graveyard from anywhere, you draw a card, lose 1 life, and put a plan counter on this enchantment.
    When the third plan counter is put on this enchantment, sacrifice it and create three 2/2 colorless Robot Villain artifact creature tokens.
    ```

- **Vision of Love** - 1R - Instant
  - Stats: GIH WR: 49.6; # GIH: 3590; OH WR: 47.1; IIH: -0.3
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "You may sacrifice an artifact or discard a card. If you do, draw two cards."}}`
  - oracle_text:

    ```text
    You may sacrifice an artifact or discard a card. If you do, draw two cards.
    ```

- **Rewrite History** - 2U - Enchantment — Plan
  - Stats: GIH WR: 48.9; # GIH: 2063; OH WR: 45.4; IIH: -3.7
  - role_tags: ["card_draw", "rummage_or_loot"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "Whenever one or more creatures you control become tapped, draw a card, then discard a card and put a plan counter on this enchantment."}}`
  - oracle_text:

    ```text
    Whenever one or more creatures you control become tapped, draw a card, then discard a card and put a plan counter on this enchantment.
    When the fourth plan counter is put on this enchantment, sacrifice it. When you do, return up to two target instant and/or sorcery cards from your graveyard to your hand.
    ```

- **Death to Our Enemies** - 2R - Enchantment — Plan
  - Stats: GIH WR: 47.4; # GIH: 1849; OH WR: 48.9; IIH: -4.0
  - role_tags: ["treasure_maker"]
  - role_details: `{}`
  - oracle_text:

    ```text
    Whenever you cast a noncreature spell, create a tapped Treasure token and put a plan counter on this enchantment.
    When the fourth plan counter is put on this enchantment, sacrifice it. When you do, it deals 7 damage divided as you choose among one or two targets.
    ```

- **Armor Wars** - 2UR - Enchantment — Saga
  - Stats: GIH WR: 48.4; # GIH: 1145; OH WR: None; IIH: -1.4
  - role_tags: ["card_draw"]
  - role_details: `{"smoothing": {"kind": "card_draw", "raw_text": "(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)"}}`
  - oracle_text:

    ```text
    (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
    I — You may draw a card for each artifact you control. If you do, each opponent draws a card.
    II — Artifact spells you cast this turn cost {1} less to cast.
    III — This Saga deals X damage to target opponent, where X is the greatest mana value among artifacts you control.
    ```
