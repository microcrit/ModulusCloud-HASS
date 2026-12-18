# Modulus Cloud for Home Assistant

Install `custom_components/modulus_cloud` in the Home Assistant configuration directory, restart Home Assistant, then add Modulus Cloud from the integration screen. Enter the Modulus Cloud base URL and a valid Modulus account session token as the bearer token.

The integration polls project metadata every five minutes. It creates project count and storage usage sensors, plus a camera entity that renders the latest projects as a grid snapshot. The token is the account session token accepted by the Modulus Cloud API and expires with that account session.
