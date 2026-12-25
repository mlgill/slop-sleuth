# Upstream contributions

Slop Sleuth retains the MIT license and copyright notice in [LICENSE](LICENSE).

The structured semantic-review payload and substantial-prose rule adapt concepts
and code from [Sam Havens's PR 125](https://github.com/eric-tramel/slop-guard/pull/125),
revision `fcfa7072b409bcf498b7d43e6ef71d0656db93c4`.
Slop Sleuth supplies its own audience profiles, phrase inventory, and review criteria.

The report-only `slop-sleuth-hook` adapter, hook fixtures, and their tests derive from
[Eric Tramel's PR 123](https://github.com/eric-tramel/slop-guard/pull/123), revision
`b38a416ea60c0ac86936dc3cbb5493f66cf778f7`. Slop Sleuth adds explicit preset selection.

Copyright (c) 2026 Eric W. Tramel. These contributions are distributed under the
MIT license reproduced in LICENSE and included in the package distribution.

## Local reader

Copyright (c) 2026 Michelle Gill. The reader code, inline artwork and sample
draft are distributed under the MIT license in LICENSE. The public snapshot
includes the local browser reader and Marked processor. The UI draws inspiration
from [Slop Sans by Context](https://github.com/context-dot-dev/slopsans).

## Repository artwork and fonts

The inherited landing and benchmark trees contain Literata and Rubik Wet Paint under the [SIL Open Font License](FONT-LICENSE.txt). The Python package includes a modified Literata face, Slop Sleuth Weighted, with its [OFL notice](src/slop_sleuth_reader/font/OFL.txt).

## Rule contributors

- [@SinatrasC](https://github.com/SinatrasC) contributed to closing-aphorism, copula-chain, extreme-sentence, paragraph-balance, paragraph-cv, slop-phrase, slop-word.

- [@chris-alexiuk](https://github.com/chris-alexiuk) contributed to intrasentence-keyword-bold.

- [@eric-tramel](https://github.com/eric-tramel) contributed to ai-disclosure, blockquote-density, bold-term-bullet-run, bullet-density, closing-aphorism, colon-density, contrast-pair, copula-chain, em-dash-density, extreme-sentence, horizontal-rule-overuse, intrasentence-keyword-bold, paragraph-balance, paragraph-cv, phrase-reuse, pithy-fragment, placeholder, rhythm, setup-resolution, slop-phrase, slop-word, structural-pattern, tone-marker, weasel-phrase.
