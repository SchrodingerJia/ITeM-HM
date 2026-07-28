import os
import shutil

result_path = r'.\assets'
copyied_result_path = r'.\result_backup\assets_1'
removed_files = ['.txt', '.jpeg', '.xml', '.json']

def reset(path, copyied_path):
    shutil.copytree(path, copyied_path, dirs_exist_ok=True)
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith(tuple(removed_files)):
                file_path = os.path.join(root, file)
                os.remove(file_path)

reset(result_path, copyied_result_path)