# Changelog

## [0.2.2](https://github.com/hemocyte/pagurus/compare/v0.2.1...v0.2.2) (2027-01-02)
<!-- birgus: d5ff2dcb89ac96ba73649dd81094f8ff4374c623 -->

### Bug Fixes

* don't report DL3006 for a stage named with a variable in a variable, and fix other rare differences from hadolint ([#35](https://github.com/hemocyte/pagurus/issues/35)) ([987fa6d](https://github.com/hemocyte/pagurus/commit/987fa6d58efc03185f3978a6064c5d685f5f02c1))
* don't install a program that stops with an error when it starts ([#42](https://github.com/hemocyte/pagurus/issues/42)) ([473bd04](https://github.com/hemocyte/pagurus/commit/473bd048be31ef44496290f7620dc882f6ac5b80))

### Performance Improvements

* check shell scripts a fifth faster, by setting all variables in one line ([#33](https://github.com/hemocyte/pagurus/issues/33)) ([3713872](https://github.com/hemocyte/pagurus/commit/3713872db8ff4a3b28b89415c88c498577ab7d20))
* read the scripts of a large Dockerfile on every processor ([#34](https://github.com/hemocyte/pagurus/issues/34)) ([b0c2091](https://github.com/hemocyte/pagurus/commit/b0c2091c39ef0ac2d45a8172bbc7671ba87f9e21))
* use Limulus 0.4.1 ([#44](https://github.com/hemocyte/pagurus/issues/44)) ([d5ff2dc](https://github.com/hemocyte/pagurus/commit/d5ff2dcb89ac96ba73649dd81094f8ff4374c623))

## [0.2.1](https://github.com/hemocyte/pagurus/compare/v0.2.0...v0.2.1) (2027-01-01)
<!-- birgus: 1cdfa4ab48b564f13afe56620e9ed9188263af40 -->

### Bug Fixes

* refuse a config file with a byte order mark in a comment or name, and move to Blood 0.0.30 ([#28](https://github.com/hemocyte/pagurus/issues/28)) ([3d945c3](https://github.com/hemocyte/pagurus/commit/3d945c3cc620761c98806d13f6f34e9117f8be28))
* don't crash on functions that call each other thousands of levels deep, with Limulus 0.3.0 ([#30](https://github.com/hemocyte/pagurus/issues/30)) ([b50d02b](https://github.com/hemocyte/pagurus/commit/b50d02b816344937c416183ddf8a9a8e97f5e7c3))
* keep the old version if the new one doesn't work, and try again after a stalled download ([#31](https://github.com/hemocyte/pagurus/issues/31)) ([1cdfa4a](https://github.com/hemocyte/pagurus/commit/1cdfa4ab48b564f13afe56620e9ed9188263af40))

## [0.2.0](https://github.com/hemocyte/pagurus/compare/v0.1.4...v0.2.0) (2027-01-01)
<!-- birgus: 9e9c2f496dbaeb1668816bf84b2618983747741d -->

### Features

* add the command update and an install script ([#25](https://github.com/hemocyte/pagurus/issues/25)) ([9e9c2f4](https://github.com/hemocyte/pagurus/commit/9e9c2f496dbaeb1668816bf84b2618983747741d))

## [0.1.4](https://github.com/hemocyte/pagurus/compare/v0.1.3...v0.1.4) (2026-12-31)
<!-- birgus: 6f6122acf8d69cb9a1351d985bc8646922b93000 -->

### Bug Fixes

* complete the documentation on updates, CI, completion and config files ([#21](https://github.com/hemocyte/pagurus/issues/21)) ([6f6122a](https://github.com/hemocyte/pagurus/commit/6f6122acf8d69cb9a1351d985bc8646922b93000))

## [0.1.3](https://github.com/hemocyte/pagurus/compare/v0.1.2...v0.1.3) (2026-12-30)


### Bug Fixes

* take whole numbers of any size in config files, and move to Blood 0.0.28 ([#9](https://github.com/hemocyte/pagurus/issues/9)) ([829e115](https://github.com/hemocyte/pagurus/commit/829e115c4a49f7b6fcfe573db7aae6312670a2c0))

## [0.1.2](https://github.com/hemocyte/pagurus/compare/v0.1.1...v0.1.2) (2026-12-29)


### Bug Fixes

* rename Hemolint to Pagurus ([#6](https://github.com/hemocyte/pagurus/issues/6)) ([17d836d](https://github.com/hemocyte/pagurus/commit/17d836d57780fd9aa278f5f594ee719b6c77fd45))

## [0.1.1](https://github.com/mschieller/hemolint/compare/v0.1.0...v0.1.1) (2026-12-26)


### Performance Improvements

* check scripts with thousands of branches in a fraction of the time ([#3](https://github.com/mschieller/hemolint/issues/3)) ([e062cee](https://github.com/mschieller/hemolint/commit/e062cee49ed6b4fcd64cab3e515d20d25b5066d8))

## 0.1.0 (2026-12-26)


### Features

* check Dockerfiles like hadolint 2.17.0 ([0dccbca](https://github.com/mschieller/hemolint/commit/0dccbca1e12b92e12a3b954bec240d5be483ac6b))
