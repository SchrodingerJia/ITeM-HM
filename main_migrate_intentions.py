from test_migrator import TestMigrator

def migrate(app_tag, func_tag):
    migrator = TestMigrator()
    migrator.perform_test_intentions(app_tag, func_tag, app_tag)

def migrate_all(testcases):
    migrator = TestMigrator()
    for app_tag, func_tag in testcases:
        try:
            migrator.perform_test_intentions(app_tag, func_tag, app_tag)
        except Exception as e:
            with open('migrate_intentions_error.txt', 'a') as f:
                f.write(f'{app_tag} {func_tag} {e}\n')

if __name__ == '__main__':
    all_testcases = []
    for category_index in range(1,7):
        for app_index in range(1,4):
            for func_index in range(1,4):
                all_testcases.append((f'a{category_index}{app_index}',f'b{category_index}{func_index}'))
    migrate_all(all_testcases)
