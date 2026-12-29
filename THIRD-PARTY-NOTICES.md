# Third-party notices

The toolkit code, documentation, first-party skills and original materials are licensed under GPL-3.0-or-later, to the extent the project holds rights in them. Include [LICENSE](LICENSE) when you share them. When you distribute a build, also provide its corresponding source as the GPL requires. Versions before 0.2.0 remain under the MIT License.

Marelle 2 Regular (`src/storybook_toolkit/fonts/Marelle2-Regular.ttf`) is copyright 2026 Ministère de l’Éducation nationale, de l’Enseignement supérieur et de la Recherche, Laurent Bourcellier, Jonathan Fabreguettes and Rosalie Wagner, with Reserved Font Name "Marelle". It is distributed unmodified under the SIL Open Font License 1.1; the complete original copyright notice and license are in `src/storybook_toolkit/fonts/LICENSE`. The font retains its own license.

The skills listed in `skills-lock.json`, under `.agents/skills/`, are copies from `hershalpandya/skills`. These parts of them are third-party and keep their MIT License, which is in each skill's directory. They are repository maintenance skills.

- `security-audit`, copyright Cloudflare, Inc., https://github.com/cloudflare/security-audit-skill, unmodified, at commit `ff8913ca900023b4b50b7d0db54fb9c321d7d29f`.
- `harden/test-audit.md`, adapted from the `test-audit` skill, copyright OpenClaw Foundation, https://github.com/openclaw/openclaw, last compared at commit `2c02f45278be9921fa69f04e3e793952977fed0e`. The license is in `harden/LICENSE-openclaw`.
- Every other skill with a `LICENSE` file, copyright Matt Pocock, https://github.com/mattpocock/skills, unmodified, at commit `558baad362af1352fb24c7998d758ba15ed8d581`.

## Dependency license review

Reviewed in December 2026 against `uv.lock`. These packages are installed separately and are not bundled with the toolkit.

| Package | Version | License | Use |
| --- | --- | --- | --- |
| Pillow | 13.0.0 | MIT-CMU | Runtime |
| reportlab | 5.1.3 | BSD | Runtime |
| charset-normalizer | 3.5.3 | MIT | Runtime, through reportlab |
| pytest | 9.2.0 | MIT | Development only |
| iniconfig | 2.3.1 | MIT | Development only |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | Development only |
| pluggy | 1.7.0 | MIT | Development only |
| pygments | 2.21.0 | BSD-2-Clause | Development only |
| colorama | 0.4.6 | BSD-3-Clause | Development only, on Windows |

All are permissive licenses compatible with GPLv3. The Marelle 2 font is a separate, unmodified file under its own SIL Open Font License 1.1.
