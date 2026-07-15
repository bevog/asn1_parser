ASN1 Play — Offline Standalone
================================

Double-click Asn1Play.exe to open the local web UI (no internet, no Python install).

CLI examples (from this folder in a terminal):

  Asn1Play.exe --list-schemas
  Asn1Play.exe --cli -i @data\sample_data\TCA\eUICC_Profile_Package\v3_3_1\PROFILE_OPERATIONAL1.hex ^
      --input-format der --output-format asn1 ^
      --schema TCA_EPP_v3_3_1 --object ProfileElement

  Asn1Play.exe --web --no-browser --port 8765

This package embeds schemas for GSMA SGP.22, GSMA SGP.32, and TCA eUICC Profile Package (SAIP).

Upstream project (GPL-3.0): https://github.com/impratikjaiswal/asn1Play
Website prototype: https://amenitypj.in/asn1Play
