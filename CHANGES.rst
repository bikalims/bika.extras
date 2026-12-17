Changelog
=========

1.0.6 (unreleased)
------------------

- Separate worksheet titles (Appearance) and keyword editing (Analyses) in Dexterity Setup.
- Leave batch receipt notifications to senaite.receivedemail.

1.0.5 (2026-12-15)
------------------

This release supports Ingwe 4.3 and Bika Aquaculture on SENAITE 2.7.

- Add a Registration Number field to Sample Points and support it in
  imports and listings.
- Link imported Sample Points only to existing, unambiguous Sample Types.
- Support Dexterity Supplier Contacts and Analysis Categories in imports.
- Keep the Sampler column hidden by default and read-only when shown.
- Handle original and duplicate analyses together during worksheet
  unassignment.
- Exclude overdue reference samples from the current listing and leave
  disposed and inactive samples unchanged during expiry checks.
- Fall back to default stickers when Sample Type settings are missing
  or malformed.
- Check permissions before importing setup data. Roll back failed imports
  and report the outcome without exposing a traceback.


1.0a1 (unreleased)
------------------

- Initial release.
  [lunga001]
