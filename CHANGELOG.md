# Changelog

## 2026-12-26

### Added
- Local name and place lists (`app/data/local_names.py`, `app/data/local_places.py`) for countries that have no Mimesis or Faker locale.
- Phone numbers drawn from each country's published mobile pattern, using the real calling code, then kept only when the `phonenumbers` library accepts them.

### Changed
- Every supported country now returns a profile without crashing. Countries with no calling code (Antarctica and uninhabited territories) return `N/A` for the phone instead of a made-up number.
- Hong Kong phones are retried until they fall in an allocated `+852` range, and the Hong Kong postcode is `N/A`.
- Countries with no postal system (Qatar, United Arab Emirates) return an empty postcode.
- Names for countries without a locale are a local name where one is listed, otherwise `Synthetic <Country> Resident`, instead of `John Doe (XX)` or `Sample User`.
- Cities for those countries come from the local place list instead of an English placeholder such as `City (XX)`.
- A dedicated country generator that emits a phone the library rejects is replaced with a valid one.
- Andorra names are limited to two words so the Andorra validator no longer rejects its own output.
- Generic profile gender is male or female only.

### Removed
- Unused `rstr` fallback in the phone pattern sampler (`rstr` is not a dependency) and a duplicate `date` import in the Hong Kong generator.
