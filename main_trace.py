from test_executor import TestExecutor

def test_case(app_tag, functionality_tag):
    executor = TestExecutor()
    executor.execute_test_case(app_tag, functionality_tag)

def test_cases(testcases):
    executor = TestExecutor()
    for app_tag, functionality_tag in testcases:
        try:
            executor.execute_test_case(app_tag, functionality_tag)
        except Exception as e:
            print(f'Error from {app_tag} {functionality_tag}: {e}')

if __name__ == '__main__':
    all_testcases = []
    for category_index in range(1,7):
        for app_index in range(1,4):
            for func_index in range(1,4):
                all_testcases.append((f'a{category_index}{app_index}',f'b{category_index}{func_index}'))
    test_cases(all_testcases)