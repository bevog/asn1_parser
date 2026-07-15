from pathlib import Path

from play_helpers.ph_modes_error_handling import PhErrorHandlingModes

from asn1_play.generated_code.asn1.asn1 import Asn1
from asn1_play.generated_code.asn1.asn1_versions import Asn1Versions
from asn1_play.main.data_type.data_type_master import DataTypeMaster
from asn1_play.main.helper.data import Data
from asn1_play.main.helper.folders import Folders
from asn1_play.main.helper.formats import Formats

root = Path(__file__).resolve().parents[1] / "vendor" / "asn1Play"
Folders.top_folder_path = [str(root)]

hex_path = (
    root
    / "data"
    / "sample_data"
    / "TCA"
    / "eUICC_Profile_Package"
    / "v3_3_1"
    / "PROFILE_OPERATIONAL1.hex"
)
hex_data = hex_path.read_text(encoding="utf-8").strip()
print("hex len", len(hex_data))

dt = DataTypeMaster()
d = Data(
    input_data=hex_data,
    input_format=Formats.DER,
    output_format=Formats.ASN1,
    asn1_element=Asn1(Asn1Versions.TCA_EPP_v3_3_1, "ProfileElement"),
    quite_mode=True,
    print_input=False,
    print_output=False,
    print_info=False,
)
dt.process_safe(PhErrorHandlingModes.CONTINUE_ON_ERROR, data=d)
out = dt.get_output_data()
print("OUT type", type(out), "len", len(str(out)) if out else None)
print(str(out)[:400] if out else out)
