from tyefi.__init__ import *
from ty3.proc import *
from tyefi.dsp.dsprest import *
import xml


def main():    
    info("Checking for updated profile...")
    
    seq_file_in = TYEFI_DSP_PROJECT_DIR["output/tyefi_seq.xml"]
    params_file_in = TYEFI_DSP_PROJECT_DIR["output/tyefi.params"]
    schema_file_in = TYEFI_DSP_PROJECT_DIR["output/tyefi.xml"]
    
    if not seq_file_in.exists or not params_file_in.exists or not schema_file_in.exists:
        error("No updated profile found. Exiting.")
        exit(1)
    
    seq_file_out = TYEFI_DSP_PROJECT_DIR["tyefi.xml"]
    params_file_out = TYEFI_DSP_PROJECT_DIR["tyefi.params"]
    schema_file_out = TYEFI_DSP_SCHEMA_DIR["tyefi.xml"]
    
    if schema_file_in.checksum == schema_file_out.checksum:
        info(f"schema file {schema_file_in} matches existing schema file {schema_file_out}. Skipping update.")
    else:
        info(f"Updating schema file {schema_file_out} with {schema_file_in}...")
        schema_file_in.copy_to(schema_file_out, overwrite=True)
    
    if seq_file_in.checksum == seq_file_out.checksum and params_file_in.checksum == params_file_out.checksum:
        info(f"seq/params files {seq_file_in} and {params_file_in} match existing seq/params files {seq_file_out} and {params_file_out}. Skipping update.")
    else:
        info(f"Updating seq/params files {seq_file_out} and {params_file_out} with {seq_file_in} and {params_file_in}...")
        seq_file_in.copy_to(seq_file_out, overwrite=True)
        params_file_in.copy_to(params_file_out, overwrite=True)
        
        info("Calling mergeparameters to update tyefi.xml with new parameters...")
        proc = run_proc(["mergeparameters", seq_file_out.absolute, params_file_out.absolute])
        if proc.return_code != 0:
            error(proc.stderr)
            error("mergeparameters failed. Exiting.")
            exit(1)
        else:
            info(proc.stdout)
            info("mergeparameters succeeded. tyefi.xml updated with new parameters.")
        
        info("Copying updated tyefi.xml to profile directory...")
        profile_file = TYEFI_DSP_PROFILES_DIR["tyefi.xml"]
        seq_file_out.copy_to(profile_file, overwrite=True)
        
        dsprest = DspRest(dsp_schema_file=schema_file_out)
        info("Reloading profile in DSP...")
        
        result = dsprest.set_profile(profile_file)
        if not result.is_success:
            error(f"Failed to set profile:")
            result.print_errors()
            exit(1)
        else:
            info("Profile updated successfully.")
        
        info("requesting updated checksum from DSP...")
        result = dsprest.get_checksum()
        
        if not result.is_success:
            error(f"Failed to get checksum:")
            result.print_errors()
            exit(1)
            
        checksums: DspChecksumsResponse = result.value
        if checksums is not None:
            info(f"Updated profile checksums: MD5: {checksums.length.md5}, SHA1: {checksums.length.sha1}")
            
        info("Updating profile file with new checksums...")
        doc = xml.etree.ElementTree.parse(profile_file.absolute)
        root = doc.getroot()
        meta = root.find("beometa")
        md5_node = xml.etree.ElementTree.Element("metadata", attrib={"type": "checksum"})
        md5_node.text = checksums.length.md5
        meta.append(md5_node)
        sha1_node = xml.etree.ElementTree.Element("metadata", attrib={"type": "checksum_sha1"})
        sha1_node.text = checksums.length.sha1
        meta.append(sha1_node)
        
        info("Writing updated profile file to disk...")
        doc.write(profile_file.absolute, xml_declaration=True, encoding="utf-8")
        
        info("Re-uploading updated profile to DSP...")
        result = dsprest.set_profile(profile_file)
        if not result.is_success:
            error(f"Failed to set profile: {result.error_message}")
            result.print_errors()
            exit(1)
        else:
            info("Profile updated successfully.")
        
        if result.rest_response["match"]:
            info("New profile checksum matches expected checksum from DSP response.")
        else:
            error("New profile checksum does NOT match expected checksum from DSP response.")
            exit(1)
        
        info("Profile update complete.")

if __name__ == "__main__":
    main()