# ProtonTrace

ProtonTrace retrieves public ProtonMail key metadata for a given email address.

It displays:
- validity status
- PGP key creation date
- encryption type
- fingerprint
- public key

## Install

```bash
pip3 install -r requirements.txt
```

## Usage

```bash
python3 protontrace.py
```

## Note

The creation date is the PGP key creation date, not guaranteed to be the ProtonMail account creation date.

Use only for legal OSINT investigations.

## License

GLWTS Public License. See LICENSE.
