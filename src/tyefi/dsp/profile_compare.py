import xml
import argparse
import xml.etree
from beget.core.args import *
from beget.core.log import *
from beget.core.fs import *
import xml.etree.ElementTree as ET 


invalid_params = ["Program Data", "DM0 Data", "DM1 Data"]


profile1 = path(get_arg(0))
profile2 = path(get_arg(1))

if profile1 == None or not profile1.exists():
    error(f"profile1 '{profile1}' not found, using default")
    profile1 = path("/home/tye/src/tyefi/dsp/profiles/tyefi/tyefi.xml")

if profile2 == None or not profile2.exists():
    error(f"profile2 '{profile2}' not found, using default")
    profile2 = path("/home/tye/src/tyefi/dsp/profiles/tyefi/tyefi2.xml")


tree1 = ET.parse(profile1.absolute)
tree2 = ET.parse(profile2.absolute)

root1 = tree1.getroot()
root2 = tree2.getroot()

def get_profile_data(root: ET.Element):
    page = root.find("page")
    if page is None:
        error("page not found")
        return None
    
    page_data = {}
    
    for item in page.findall("action"):
        name = item.get("ParamName")
        if name is None:
            error("ParamName not found")
            continue
        
        
        if name.find(".") > 0:
            name = name.split(".")[-1]

        if name in invalid_params:
            continue
        
        value = item.text.replace(" ", "")
        
        if value is None:
            error("item value not found")
            continue
        page_data[name] = value
    
    return page_data



data1 = get_profile_data(root1)
data2 = get_profile_data(root2)

if data1 is None or data2 is None:
    error("failed to get profile data")
    exit(1)

for key in data1.keys():
    if key not in data2:
        warn(f"key 'profile1::{key}' not found in profile2. value: {data1[key]}")
    elif data1[key] != data2[key]:
        warn(f"param '{key}' value mismatch: profile1::{data1[key]} != profile2::{data2[key]}")
        
for key in data2.keys():
    if key not in data1:
        warn(f"key 'profile2::{key}' not found in profile1. value: {data2[key]}")


