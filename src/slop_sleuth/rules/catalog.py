"""Builtin rule catalog for the packaged Slop Sleuth pipeline."""

DEFAULT_RULE_PATHS: tuple[str, ...] = (
    "slop_sleuth.rules.word.slop_word.SlopWordRule",
    "slop_sleuth.rules.sentence.slop_phrase.SlopPhraseRule",
    "slop_sleuth.rules.paragraph.structural_pattern.StructuralPatternRule",
    "slop_sleuth.rules.sentence.tone_marker.ToneMarkerRule",
    "slop_sleuth.rules.sentence.weasel_phrase.WeaselPhraseRule",
    "slop_sleuth.rules.sentence.ai_disclosure.AIDisclosureRule",
    "slop_sleuth.rules.sentence.placeholder.PlaceholderRule",
    "slop_sleuth.rules.passage.rhythm.RhythmRule",
    "slop_sleuth.rules.passage.em_dash_density.EmDashDensityRule",
    "slop_sleuth.rules.sentence.contrast_pair.ContrastPairRule",
    "slop_sleuth.rules.sentence.intrasentence_keyword_bold.IntrasentenceKeywordBoldRule",
    "slop_sleuth.rules.sentence.setup_resolution.SetupResolutionRule",
    "slop_sleuth.rules.passage.colon_density.ColonDensityRule",
    "slop_sleuth.rules.sentence.pithy_fragment.PithyFragmentRule",
    "slop_sleuth.rules.paragraph.bullet_density.BulletDensityRule",
    "slop_sleuth.rules.paragraph.blockquote_density.BlockquoteDensityRule",
    "slop_sleuth.rules.paragraph.bold_term_bullet_run.BoldTermBulletRunRule",
    "slop_sleuth.rules.paragraph.horizontal_rule_overuse.HorizontalRuleOveruseRule",
    "slop_sleuth.rules.passage.phrase_reuse.PhraseReuseRule",
    "slop_sleuth.rules.passage.copula_chain.CopulaChainRule",
    "slop_sleuth.rules.passage.extreme_sentence.ExtremeSentenceRule",
    "slop_sleuth.rules.passage.closing_aphorism.ClosingAphorismRule",
    "slop_sleuth.rules.passage.paragraph_rhythm.ParagraphBalanceRule",
    "slop_sleuth.rules.passage.paragraph_rhythm.ParagraphCVRule",
)

WRITING_QUALITY_RULE_PATHS: tuple[str, ...] = (
    "slop_sleuth.rules.word.qualifier_word.QualifierWordRule",
    "slop_sleuth.rules.word.pretentious_word.PretentiousWordRule",
    "slop_sleuth.rules.word.ecstatic_adjective.EcstaticAdjectiveRule",
    "slop_sleuth.rules.sentence.verbose_phrase.VerbosePhraseRule",
    "slop_sleuth.rules.sentence.throat_clearing.ThroatClearingRule",
    "slop_sleuth.rules.sentence.over_explanation.OverExplanationRule",
    "slop_sleuth.rules.sentence.redundant_pair.RedundantPairRule",
    "slop_sleuth.rules.sentence.cliche_phrase.ClichePhraseRule",
    "slop_sleuth.rules.sentence.foreign_phrase.ForeignPhraseRule",
    "slop_sleuth.rules.sentence.passive_voice.PassiveVoiceRule",
    "slop_sleuth.rules.passage.long_sentence.LongSentenceRule",
    "slop_sleuth.rules.passage.exclamation_density.ExclamationDensityRule",
    "slop_sleuth.rules.passage.emoji_in_prose.EmojiInProseRule",
    "slop_sleuth.rules.paragraph.narrative_heading.NarrativeHeadingRule",
)

PROFILE_RULE_PATHS: tuple[str, ...] = (
    "slop_sleuth.rules.passage.substantial_prose_style.SubstantialProseStyleRule",
)
ALL_RULE_PATHS: tuple[str, ...] = (
    DEFAULT_RULE_PATHS + WRITING_QUALITY_RULE_PATHS + PROFILE_RULE_PATHS
)
