<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Epsilon Membrane Frame — manifest (2026-12-25)

One invention, versioned harnesses. FAILs kept. Classical toy only.

| Version | Script | Prereg | Results | Seeds | Score |
|---|---|---|---|---|---|
| v0.1.0 | run.py / epsilon_membrane.py | prereg.md | results.json/.md | A 25122500 B 25122600 | 8/8 |
| v0.2.0 adversarial | adversarial_v02.py | prereg_v0.2.0_adversarial.md | results_v0.2.0_adversarial.json | 25122700+i | 5/8, K1/K2 triggered |
| v0.3.0 noise | noise_observer_v03.py | prereg_v0.3.0_noise_observer.md | results_v0.3.0_noise_observer.json/.md | local A/B | 6/8 H3/H8 FAIL kept |
| v0.4.0 symmetry | symmetry_autocorrect_v04.py | prereg_v0.4.0_symmetry_autocorrect.md | results_v0.4.0_symmetry_autocorrect.json/.md | A 25126000 B 25126100 | 8/8 |
| v0.5.0 partial | partial_symmetry_v05.py | prereg_v0.5.0_partial_symmetry.md | results_v0.5.0_partial_symmetry.json/.md | A 25127000 B 25127100 | 6/8 H3/H5 FAIL kept |
| v0.6.0 compositional | compositional_v06.py | prereg_v0.6.0_compositional.md | results_v0.6.0_compositional.json/.md | A 25128000 B 25128100 | 8/8 |
| v0.7.0 selector/template | selector_template_v07.py | prereg_v0.7.0_selector_template.md | results_v0.7.0_selector_template.json/.md | A 25129000 B 25129100 | 8/8 |

GitHub: https://github.com/sparkainlp-x/epsilon-membrane-frame — v0.5/v0.6/v0.7 pushed 2026-12-25 on Jean's word (previous main bed5315, v0.3+v0.4). Full suite 46/46.
External replication: zero. REPLICATION.md is the withheld-seed protocol.

## Dedupe note
Reviewer saw Symmetry.pdf and Symmetry_2.pdf byte-identical.
Workspace holds exactly one v0.4 PDF:
~/workspace/your_files/epsilon-symmetry-v04-25dec/EPSILON-SYMMETRY-V04.pdf
sha256 06f05299e0684ab0571119c195c5bc76e4f7502e2049c2e2c4e489a8e3871cff
The duplicate was an upload copy, not a second run. Count v0.4 once.

## SHA256 (files at manifest time, MANIFEST.md excluded from itself)

| File | Bytes | SHA256 |
|---|---|---|
| LINKEDIN_v0.5.0.md | 1296 | da382f167eca20b40671f68ea7e1fe40ae758ffe59e40dd1102c9bdffa082df0 |
| README.md | 3240 | ae191986f14982bf2587a58fd88326dcca19a76ce46c9197f851589045a15278 |
| REPLICATION.md | 2127 | 5cc28d6f24c1d10eee7de84144ebaed7427db0810b8f6eab494336cc6af4baa6 |
| adversarial_v02.py | 6470 | b8f1eab3e91091c7562a7ad619e5563b8d17a2cc3a5914a075db5a52094ab6b0 |
| compositional_v06.py | 5079 | 9bf6de21396bdd769435012c2ecda2aecaf990d0b11a6407b3c0b6be2e9099e3 |
| epsilon_membrane.py | 5960 | 77b58eaa20d03786b091493f5c173c00b27588d85bb26022d8b79c30ca9275ac |
| noise_observer.py | 7216 | 3b9138ef7e2ebd5be6719539486e2922b08e6d95924dd762492813b91e4f6675 |
| noise_observer_v03.py | 9811 | 333299f99d1f83408e38325be661f50fadf0481ece69d68255c21517da656d28 |
| partial_symmetry_v05.py | 8683 | 86192f6830147752756306fac9713ae78816a3565a76d40d81d82fec1ae304d5 |
| prereg.md | 2930 | 657a7bc82c0189914f30a1728f9056381afadca660e384f58623a960a3b22ba0 |
| prereg_noise_observer.md | 2902 | c2739d36c1e407add252443c879c1b58937c4617f66b632f7683169070ec7744 |
| prereg_v0.2.0_adversarial.md | 2649 | c76184259003aadb583a4276c078fb5f308bb76b25058d41320a717924c7250a |
| prereg_v0.3.0_adversarial.md | 1831 | 13fb8fe87798f718b1db798d78a440713e82359f307be96806725581521fc62f |
| prereg_v0.3.0_noise_observer.md | 2223 | c15a5c87adffc45e9c8a7d5d477f99a00c3cc52fc653a646b7d27f675719a7bb |
| prereg_v0.4.0_symmetry_autocorrect.md | 2161 | 4b810d59614ce9cc962b1efce1a4a475623730ed397032e82adcaf4b8e25d0eb |
| prereg_v0.5.0_partial_symmetry.md | 3135 | 56de35000f9e31d06b01d26e76a293470042b0e212ee1c5020fbcca13e90ff02 |
| prereg_v0.6.0_compositional.md | 2319 | 61b41e8aa1a9f0e6cccdf1ccd4338ccd76ef5ffc6b71de5feb264068b4c4db58 |
| prereg_v0.7.0_selector_template.md | 2775 | 3b019f5993924e548d5e5578a13a7a769bea7dad5c397d85b9d947a8beaeb7c4 |
| results.json | 1920 | 7195d56af10482ac563419b83169f483674747c8bb0e0aae0d2ef6c4051bf519 |
| results.md | 985 | d0118c2078b1dc46054a9f4eb8a3b0fde427180ae4dafe3a78f66b046189a184 |
| results_noise_observer.json | 12394 | c241dcdb42047642cf45fa702e6c014489db5b43ed0de39c0b9c29864545ef50 |
| results_noise_observer.md | 2619 | 80e563b406582fd5fdc62a451efde3f24f6dedb97a6e36ad55dcc08efc621a5f |
| results_v0.2.0_adversarial.json | 2009 | 642b5e50b82fba013dba21fb0bbc175c9412bf93ba9ddfe1551680e2b35b2028 |
| results_v0.2.0_exploratory.json | 454 | e23327082d4c15e576d58e0b1fcd432f28fe25ef730784d7045d804546a05655 |
| results_v0.3.0_noise_observer.json | 16839 | 86f4a16f2102e92bb8a9106cc883d89a95a09850ed57ddcf41cd77902f78d98b |
| results_v0.3.0_noise_observer.md | 2675 | da017195e72a4853d3134b6e4200361f1274fe866e7d0b4ced10520446d878c0 |
| results_v0.4.0_symmetry_autocorrect.json | 15545 | dc79204d464d71660a23e2b4a211731de909a7d5a2b1688d15e2ac3e9aecf3ae |
| results_v0.4.0_symmetry_autocorrect.md | 2210 | a9e0edfc071bc8eff738e09fa3dca85940b9f55f02d4d540609135050828aaaa |
| results_v0.5.0_partial_symmetry.json | 20036 | d337f1c152d79eec23f67cea3d642cfbc29d94153fe6e15b43afe1c5414a46a1 |
| results_v0.5.0_partial_symmetry.md | 3536 | 2a8ecffecb16031c96f991fa7f57a000f46ab3a11e0e3d8797f9f51cb7982036 |
| results_v0.6.0_compositional.json | 8053 | 0a416f01c156ad26e08c7a90ebb5a9fdf99e19c6ae0a399e64ec91de82332a68 |
| results_v0.6.0_compositional.md | 2580 | 686eaef3ae452b282c6699bb376e4ce0b316824263221b03fb61f9a5992eed6e |
| results_v0.7.0_selector_template.json | 10554 | 7a8ddedb1309aba1e5543051e398c32b4a55f0efd7d653232cbe4029763fe9eb |
| results_v0.7.0_selector_template.md | 1699 | e3ba07efbc1fd2359993695b4c41472d2d571fd48913050b19d454b864ff8a05 |
| run.py | 1475 | b76293762d57c814833482d5e427c328cc1ea581996e6b906252b63bf49a8324 |
| selector_template_v07.py | 8406 | 392dc23fcb979e724fcc560cd91226e400248c69cb48c20a115a678eedee756a |
| symmetry_autocorrect_v04.py | 6722 | 7b55a4fd00fb1da7cc4788c5df81b46b7e2a61715ea919d2d51b6e865f4699d0 |
| test_compositional_v06.py | 1151 | a34d2816ff39bb6d6dbe5d46b32b954ddb4f10dca1249c8fdb40f678ce463928 |
| test_epsilon_membrane.py | 1626 | db7cbff5d36a389cf4cb89b77e81bb21a7dc8a6174fb6b4d3ddd887dd6efb3e1 |
| test_noise_observer.py | 1398 | 93f4ff1a9d64b1eb057043f7b354041ce534a7a94ed3faa3bcaab69b3a640fd5 |
| test_noise_observer_v03.py | 1197 | 97f9465a23823d6e4cff9f5e0b007b4cda0eb6d06c66c381958ac82ca149b570 |
| test_partial_symmetry_v05.py | 2569 | 060f8c2e29b2ceec73e8feedf74849982ddd0b021571da85368e2404401b920a |
| test_selector_template_v07.py | 1123 | 3c6b1a44a39f1229a381cb6f230a22c48a53fa85ff571698e091104d44bad984 |
| test_symmetry_autocorrect_v04.py | 1095 | 6b65a7ffaf656d83b5747ae94771039c8bfc7b27245688db7b16a35f2b2b5b35 |
| verify_schema.py | 1887 | eb544d2cbbf4e483f920e84615fb44813841d9f0b427aaff5a4de0880552d4b9 |
