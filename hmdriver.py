import os
import re
from omegaconf import OmegaConf
from PIL import Image
import json
import time

class HMDriver:
    def __init__(self, DEVICE_ID = None):
        self.device_id = DEVICE_ID
        self.connect_type = "Remote" if DEVICE_ID is not None and':' in DEVICE_ID else "Local"
        self.screenbounds = self.get_screenbounds()
    
    def call_hdc(self, command):
        """
        Call hdc command
        
        :param command: command to be executed
        :param deviceId: device id or IP:PORT(remote device)
        :param remote_device: if remote device
        :return: command result"""
        command_result = ''
        if self.device_id is None:
            command_text = 'hdc %s' % command
        elif self.connect_type == "Remote":
            command_text = 'hdc -s %s %s' % (self.device_id, command)
        else:
            command_text = 'hdc -t %s %s' % (self.device_id, command)
        # print("command: %s" % command_text)
        results = os.popen(command_text, "r")
        while 1:
            line = results.readline()
            if line == '':
                break
            command_result += line.replace('\r\n', '')
        results.close()
        return command_result
    
    def get_screenbounds(self):
        """
        Get screen bounds using regex to extract resolution
        
        :return: tuple of (width, height) or None if not found
        """
        result = self.call_hdc('shell hidumper -s 10 -a screen | findstr supportedMode')
        pattern = r'supportedMode\[\d+\]: (\d+)x(\d+)'
        match = re.search(pattern, result)
        
        if match:
            return (int(match.group(1)), int(match.group(2)))
        else:
            raise KeyError("Device not found")
        
    def checkPackageInstall(self, pkName):
        """
        Check if package is installed

        :param pkName: package name
        :return: True if installed, False if not installed
        """
        result = self.call_hdc('shell bm dump -a')
        return pkName in result

    def clear(self, bundleName:str):
        """
        Clear app data and cache

        :param bundleName: package name
        """
        result = self.force_stop(bundleName)
        result += self.call_hdc('shell bm clean -n %s -d' % bundleName)
        result += self.call_hdc('shell bm clean -n %s -c' % bundleName)
        return result

    def force_stop(self, bundleName):
        """
        Force stop app
        :param bundleName: package name
        """
        return self.call_hdc('shell aa force-stop %s' % bundleName)

    def start_activity(self, bundleName, abilityName):
        """
        Start activity
        :param bundleName: bundle name (app name)
        :param abilityName: ability name (page name) or '(x,y)' for click
        """
        if '(' in abilityName and ')' in abilityName:
            location = tuple(float(x) for x in abilityName.replace('(','').replace(')','').split(','))
            self.click(location)
        if abilityName in bundleName:
            bundleName = bundleName.replace(abilityName+'.', '')
        return self.call_hdc('shell aa start -a %s -b %s' % (abilityName, bundleName))

    def checkIfInstalled(self, pkName, activityName):
        """
        Check if package is installed and start activity

        :param pkName: package name
        :param activityName: activity name
        """
        if self.checkPackageInstall(pkName):
            self.call_hdc('shell aa force-stop %s' % pkName)
            time.sleep(0.5)
            self.start_activity(pkName, activityName)
            time.sleep(3)
        else:
            raise ValueError(f"Package {pkName} is not installed!")

    def mkdirs(self, dirPath):
        """
        Create directory if not exist

        :param dirPath: directory path
        :return: result of command
        """
        result = None
        if not self.ls(dirPath):
            result = self.call_hdc('shell mkdir -p %s' % dirPath)
        return result

    def ls(self, path):
        """
        List files in directory

        :param path: directory path
        """
        result = self.call_hdc('shell ls -l %s' % path)
        if "No such file or directory" in result:
            return False
        else:
            return True
        
    def pull(self, remote, local):
        """
        Pull file from device to local

        :param remote: remote file path
        :param local: local file path
        """
        result = None
        if self.ls(remote):
            result = self.call_hdc('file recv %s %s' % (remote, local))
        return result

    def delete(self, filePath):
        """
        Delete file on device

        :param filePath: file path
        """
        result = self.call_hdc('shell rm -rf %s' % filePath)
        return repr(result)

    def is_valid(self, file):
        """
        Check if image file is valid

        :param file: file path
        :return: True if valid, False if not valid
        """
        valid = True
        try:
            Image.open(file).load()
        except OSError:
            valid = False
        return valid

    def screencap(self, saveFile):
        """
        Take screenshot and save to file

        :param saveFile: file path to save screenshot
        """
        if '.jpeg' not in saveFile:
            raise ValueError('File extension must be .jpeg')
        tmpDir = '/data/local/tmp'
        self.mkdirs(tmpDir)
        remoteFile = tmpDir+'/'+'temp.jpeg'
        self.call_hdc('shell snapshot_display -f %s' % remoteFile)
        self.pull(remoteFile, saveFile)
        self.delete(remoteFile)
        valid = self.is_valid(saveFile)
        if not valid:
            patch = Image.new("RGBA", self.screenbounds, "#FFFFFF")
            patch.save(saveFile)

    def _json_to_xml_direct(self, json_file_path, declare=True):
        """
        Args:
            json_file_path (str): Path of JSON
            label (bool, optional): Including XML declare. Defaults to True.
            
        Returns:
            str: XML string
        """
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        def node_to_xml(node, indent=0):
            indent_str = "  " * indent
            attributes = node.get('attributes', {})
            children = node.get('children', [])

            if attributes.get('type') == 'WindowScene':
                return ''

            tag_name = attributes.get('type', 'node')
            if not tag_name:
                tag_name = 'node'
            
            attrs = []
            for key, value in attributes.items():
                if '&' in value:
                    value = value.replace('&', '&amp;')
                if '<' in value:
                    value = value.replace('<', '&lt;')
                if '>' in value:
                    value = value.replace('>', '&gt;')
                if '"' in value:
                    value = value.replace('"', '&quot;')
                if "'" in value:
                    value = value.replace("'", '&apos;')
                attrs.append(f'{key}="{value}"')
            
            attr_str = ' ' + ' '.join(attrs) if attrs else ''
            
            if children:
                children_xml = []
                children_xml.append(f'{indent_str}<{tag_name}{attr_str}>')
                for child in children:
                    children_xml.append(node_to_xml(child, indent + 1))
                children_xml.append(f'{indent_str}</{tag_name}>')
                return '\n'.join(children_xml)
            else:
                return f'{indent_str}<{tag_name}{attr_str}/>'
        
        if declare:
            return '<?xml version="1.0" encoding="UTF-8"?>\n' + node_to_xml(data)
        else:
            try:
                return node_to_xml(data)
            except json.decoder.JSONDecodeError:
                print(f'Error decoding JSON from file: {json_file_path}')
                raise

    def dump_layout(self, dump_file = 'temp.json', return_xml = False, declare = True):
        """
        Dump layout of current screen

        :param dump_file: file path to save dump
        :param return_xml: return xml string if True (delete dump_file), else return json object (keep dump_file)
        """
        tmpDir = '/data/local/tmp'
        self.mkdirs(tmpDir)
        remoteFile = tmpDir + '/' + 'hierarchy.json'
        self.call_hdc('shell uitest dumpLayout -p %s' % remoteFile)
        self.pull(remoteFile, dump_file)
        time.sleep(0.5)
        self.delete(remoteFile)
        if return_xml:
            layout_data = self._json_to_xml_direct(dump_file, declare)
            
        else:
            layout_data = json.load(open(dump_file, 'r', encoding='utf-8'))
        if dump_file == 'temp.json':
            os.remove(dump_file)
        return layout_data

    def get_foreground_app_info(self):
        """
        Get foreground app info

        :return: (bundle_name, main_name) or None
        """
        result = self.call_hdc('shell aa dump -a')
        
        pattern = r'AbilityRecord ID #[^\n]*\n\s+app name \[([^\]]+)\]\s+main name \[([^\]]+)\]\s+bundle name \[([^\]]+)\]\s+ability type \[([^\]]+)\]\s+state #FOREGROUND'
        matches = re.findall(pattern, result, re.DOTALL)
        
        if matches:
            return matches[0][0], matches[0][1]
        
        return None
    
    def _split_bounds(self, bounds_str:str):
        """
        Split bounds string to tuple

        :param bounds_str: bounds string
        e.g. '[0,0][1080,1920]'
        :return: tuple
        """
        bounds = bounds_str.replace('[', '').replace(']', ',')
        return tuple([int(num) for num in bounds.split(',') if num])
    
    def uiInput(self, type:str, *extra_args):
        """
        uiInput command

        :param type: command type
        """
        command = f'shell uitest uiInput {type}'
        if extra_args:
            for arg in extra_args:
                command += ' ' + str(arg)
        feedback = self.call_hdc(command)
        if 'No Error' not in feedback:
            raise Exception(feedback)
        else:
            return True
    
    def uiInput_with_location(self, type:str, bounds:dict|tuple, *extra_args):
        """
        uiInput command with location

        :param type: command type
        :param bounds: dict or tuple
        e.g. {'bounds': '[0,0][1080,1920]'} or (x, y)
        """
        if isinstance(bounds, dict):
            bounds = self._split_bounds(bounds['bounds'])
            x = (bounds[2] + bounds[0]) / 2
            y = (bounds[3] + bounds[1]) / 2
            command = f'shell uitest uiInput {type} {x} {y}'
        elif isinstance(bounds, tuple):
            command = f'shell uitest uiInput {type} {bounds[0]} {bounds[1]}'
        else:
            raise ValueError('bounds must be dict of element or tuple')
        if extra_args:
            command += ' ' + ' '.join(extra_args)
        feedback = self.call_hdc(command)
        if 'No Error' not in feedback:
            raise Exception(feedback)
        else:
            return True
    
    def click(self, arg:dict|tuple):
        """
        Click command

        :param arg: dict or tuple
        e.g. {'bounds': '[0,0][1080,1920]'} or (x, y)
        """
        return self.uiInput_with_location('click', arg)

    def double_click(self, arg:dict|tuple):
        """
        Double click command

        :param arg: dict or tuple
        e.g. {'bounds': '[0,0][1080,1920]'} or (x, y)
        """
        return self.uiInput_with_location('doubleClick', arg)
    
    def long_click(self, arg:dict|tuple):
        """
        Long click command

        :param arg: dict or tuple
        e.g. {'bounds': '[0,0][1080,1920]'} or (x, y)
        """
        return self.uiInput_with_location('longClick', arg)
    
    def input_text(self, arg:dict|tuple, text:str, enter = False):
        """
        Tnput text command

        :param arg: dict or tuple
        e.g. {'bounds': '[0,0][1080,1920]'} or (x, y)
        :param text: text to input
        """
        if ' ' in text:
            text = '"' + text + '"'
        if self.uiInput_with_location('inputText', arg, text) and enter:
            return self.input_key(2054)
        
    def input_key(self, keys:int|str|tuple):
        """
        Input key command

        :param key: key to input
        """
        if isinstance(keys, str):
            return self.uiInput('keyEvent', keys)
        elif isinstance(keys, int):
            return self.uiInput('keyEvent', str(keys))
        elif isinstance(keys, tuple):
            keys_str = ''
            for key in keys:
                keys_str += str(key) + ' '
            return self.uiInput('keyEvent', keys_str)
        else:
            raise ValueError('keys must be int, str or tuple')
        
    def fling(self, *args):
        """
        Fling command

        :param args: direction, element, location, speed...

        e.g.1 'l' or 'r' or 'u' or 'd'
        e.g.2 'l', {'bounds': '[0,0][1080,1920]'}
        e.g.3 'l', {'bounds': '[0,0][1080,1920]'}, 1000
        e.g.4 100, 100, 200, 200
        e.g.5 100, 100, 200, 200, 500
        """
        dirc = {'l': 0, 'r': 1, 'u': 2, 'd': 3}
        if len(args) == 1:              # args[0]: direction
            return self.uiInput('dircFling', str(dirc[args[0]]))
        elif len(args) == 2:            # args[0]: direction, args[1]: element
            left, top, right, bottom = self._split_bounds(args[1]['bounds'])
            x_left = (4*left + right) / 5
            x_right = (left + 4*right) / 5
            x_middle = (left + right) / 2
            y_top = (4*top + bottom) / 5
            y_bottom = (top + 4*bottom) / 5
            y_middle = (top + bottom) / 2
            match args[0]:
                case 'l':
                    return self.uiInput('fling', x_left, y_middle, x_right, y_middle)
                case 'r':
                    return self.uiInput('fling', x_right, y_middle, x_left, y_middle)
                case 'u':
                    return self.uiInput('fling', x_middle, y_bottom, x_middle, y_top)
                case 'd':
                    return self.uiInput('fling', x_middle, y_top, x_middle, y_bottom)
        elif len(args) == 3:            # args[0]: direction, args[1]: element, args[2]: speed
            left, top, right, bottom = self._split_bounds(args[1]['bounds'])
            x_left = (4*left + right) / 5
            x_right = (left + 4*right) / 5
            x_middle = (left + right) / 2
            y_top = (4*top + bottom) / 5
            y_bottom = (top + 4*bottom) / 5
            y_middle = (top + bottom) / 2
            match args[0]:
                case 'l':
                    return self.uiInput('fling', x_left, y_middle, x_right, y_middle, args[2])
                case 'r':
                    return self.uiInput('fling', x_right, y_middle, x_left, y_middle, args[2])
                case 'u':
                    return self.uiInput('fling', x_middle, y_bottom, x_middle, y_top, args[2])
                case 'd':
                    return self.uiInput('fling', x_middle, y_top, x_middle, y_bottom, args[2])
        elif len(args) == 4:            # args[0]: x1, args[1]: y1, args[2]: x2, args[3]: y2
            return self.uiInput('fling', args[0], args[1], args[2], args[3])
        elif len(args) == 5:            # args[0]: x1, args[1]: y1, args[2]: x2, args[3]: y2, args[4]: speed
            return self.uiInput('fling', args[0], args[1], args[2], args[3], args[4])
    
    def _locate_element(self, hierarchy:str, layout_data:dict|None = None):
        """
        Locate element by hierarchy

        :param hierarchy: hierarchy string
        :param layout_data: layout data
        e.g. 'ROOT91,0,0,0,1,0,1,0,0,0,0,2,0,1,3,1'
        :return: element dict
        """
        path = hierarchy.split(',')
        if layout_data is None:
            layout_data = self.dump_layout()
        root = None
        for root in layout_data['children']:
            if root['attributes']['hierarchy'] == path[0]:
                break
        if root is None:
            raise ValueError('Hierarchy not found')
        node = root
        for i, index in enumerate(path[1:]):
            for child in node['children']:
                if child['attributes']['hierarchy'] == ','.join(path[:i+2]):
                    node = child
                    break
        return node['attributes']
    
    def _check_patterns(self, widget_attributes:dict, patterns:dict) -> bool:
        """
        Check if widget attributes match patterns

        :param widget_attributes: widget attributes
        :param patterns: patterns to match
        e.g. {'type': 'Text', 'text': 'r".*Camera.*"'}
        :return: True if match, False if not match
        """
        for key, value in patterns.items():
            if key not in widget_attributes:
                return False
            if isinstance(value, str) and value.startswith('r"') and value.endswith('"'):
                if not re.match(value[2:-1], widget_attributes[key]):
                    return False
            elif widget_attributes[key] != value:
                return False
        return True

    def find_elements(self, patterns:dict, layout = None) -> list:
        """
        Find elements by patterns

        :param patterns: patterns to find elements, support multiple patterns and rexegular expression
        e.g.: {'type': 'Text', 'text': 'r".*Camera.*"'}
        :return: dict if found, None if not found
        """
        if layout is None:
            root = self.dump_layout()
        else:
            root = layout
        widgets = []
        def traverse(widget):
            if self._check_patterns(widget['attributes'], patterns):
                widgets.append(widget["attributes"])
            if 'children' in widget and widget['children']:
                for child in widget['children']:
                    traverse(child)
        traverse(root)
        return widgets

if __name__ == '__main__':
    deviceid = OmegaConf.load('config/env.yaml')['HMDriver']['deviceid']
    driver = HMDriver(deviceid)
    print(driver.fling('u'))