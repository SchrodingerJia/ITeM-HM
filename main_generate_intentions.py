from test_migrator import TestMigrator
import os 
TRACE_FOLDER = 'assets\\Trace'
INTENTION_FOLDER = 'assets\\Intention'

def intention(app_tag, func_tag):
    migrator = TestMigrator()
    migrator.generate_test_intentions(app_tag, func_tag)

def intention_folder(trace_folder=TRACE_FOLDER):
    migrator = TestMigrator()
    for app_tag in os.listdir(trace_folder):
        for func_tag in os.listdir(trace_folder + '\\' + app_tag):
            trace_file = trace_folder + '\\' + app_tag + '\\' + func_tag + '\\action_trace.json'
            intention_file = INTENTION_FOLDER + '\\' + func_tag + f'\\{app_tag}.txt'
            if os.path.exists(trace_file) and not os.path.exists(intention_file):
                migrator.generate_test_intentions(app_tag, func_tag)
                # print(app_tag, func_tag)

if __name__ == '__main__':
    intention('a23', 'b22')
