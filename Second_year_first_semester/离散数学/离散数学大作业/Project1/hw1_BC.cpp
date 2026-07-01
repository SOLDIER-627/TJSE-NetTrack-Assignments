#include <iostream>
#include <string>
#include <map>
#include <stack>
#include <vector>
#include <algorithm> //find_if

using namespace std;

// using类似typedef
using PropositionPriorityMap = map<char, int>;// 命题变项的优先级map
using PropositionSetMap = map<int, char>;// 命题变项编号
using TruthValueMap = map<int, int>;// 编号对应命题取值（0或1）

// 运算符优先级表
PropositionPriorityMap operator_priority;

// 函数声明
PropositionSetMap extractPropositions(const string& logical_formula); // 提取命题变项
int findProposition(const PropositionSetMap& prop_set, char variable); // 查找命题变项位置
int powerOfTwo(int n);// 计算2的n次幂
TruthValueMap generateBinaryValues(int prop_count, int index);// 生成命题变项的二进制取值
int evaluateFormula(const string& logical_formula, const PropositionSetMap& prop_set, const TruthValueMap& values); // 计算公式的真值
void processStacks(stack<int>& values, stack<char>& operators);// 处理运算符栈和值栈

// 提取公式中的命题变项
PropositionSetMap extractPropositions(const string& logical_formula) {
    PropositionSetMap propositions; // 临时变量
    int index = 0; // 递增
    char prev_char = '\0'; // 记录上一个字符
	char prev_operator = '\0'; // & | ^ ~不能连续出现两次
    int brackets_num = 0;
    int first_flag = 0;// 用于判断公式是否以运算符开头
    for (char c : logical_formula) { // 遍历每个字符
        if (isalpha(c)) { // 如果是字母（可能是命题变项）
            // 检查是否上一个字符也是字母（即 ab 形式）
            if (isalpha(prev_char)) {
                // 公式中出现了未连接的命题变项，例如 'ab'
				cerr << "公式中出现了未连接的命题变项" << endl;
                return {}; // 返回空的 PropositionSetMap 以示错误
            }
            // 检查是否已经存在于 propositions 中
            bool exists = false;
            for (const auto& pair : propositions) { // 遍历propositions查找
                if (pair.second == c) {
                    exists = true;
                    break;
                }
            }
            // 如果不存在，添加到 propositions
            if (!exists) {
                propositions[index++] = c;
            }
        } 
        else if ((c == '&' || c == '|' || c == '^' || c == '~')) { 
            // 处理运算符的逻辑
            if (first_flag == 0) {
                cerr << "公式以双目运算符开头" << endl;
                return {}; // 返回空的 PropositionSetMap 以示错误
            }
            // & | ^ ~不能连续出现两次
            if (prev_operator == '&' || prev_operator == '|' || prev_operator == '^' || prev_operator == '~' || prev_operator == '(') {
                cerr << "公式中出现了连续不合理运算符" << endl;
                return {}; // 返回空的 PropositionSetMap 以示错误
            }
            prev_operator = c; // 更新为当前运算符
        }
        else if (c == '(') { 
            brackets_num++;
        }
        else if (c == ')') { 
            brackets_num--;
        }
        else if (c == '#') {
            cerr << "公式中出现了未定义的符号" << endl;
            return {}; // 返回空的 PropositionSetMap 以示错误
        }
        else if (!operator_priority.count(c) && !isspace(c)) { // count(c)会返回该容器中是否包含字符c作为键
            cerr << "公式中出现了未定义的符号" << endl;
            return {}; // 返回空的 PropositionSetMap 以示错误
        }
        // 更新当前字符
        prev_char = c;
        prev_operator = c;
        first_flag = 1;
    }
    if(brackets_num != 0){
        cerr << "左右括号个数不匹配" << endl;
        return {}; // 返回空的 PropositionSetMap 以示错误
    }
    if(prev_operator == '!' || prev_operator == '&' || prev_operator == '|' || prev_operator == '^' || prev_operator == '~'){
        cerr << "单目/双目运算符无右目标" << endl;
        return {}; // 返回空的 PropositionSetMap 以示错误
    }
    return propositions;
}

// 查找命题变项的位置
int findProposition(const PropositionSetMap& prop_set, char variable) {
    for (const auto& pair : prop_set) {
        int index = pair.first;// 获取键（索引）
        char value = pair.second;// 获取值（命题变项）
        if (value == variable) {
            return index; // 找到匹配的命题变项，返回索引
        }
    }
    return -1; // 未找到，返回 -1
}

// 计算2的n次幂
int powerOfTwo(int n) {
    return 1 << n;// 左移操作符<<将数字1的二进制表示向左移动n位
}

// 生成命题变项的二进制取值
TruthValueMap generateBinaryValues(int num, int index) {
    TruthValueMap values;// int int
    // 遍历每个命题变项
    for (int i = 0; i < num; ++i) {
        // 取 index 的第 i 位的值 (0 或 1)
        int binaryValue = (index >> i) & 1;// 按位与获取第i位是0还是1
        // 将二进制值存入结果 map 中，索引为 prop_count - 1 - i，
        // 使得从最左边开始存储命题变项的值，让 index 的最低位对应最后一个命题变项
        values[num - 1 - i] = binaryValue;
    }
    return values;
}


// 计算公式的值
int evaluateFormula(const string& logical_formula, const PropositionSetMap& prop_set, const TruthValueMap& values) {
    stack<char> operators;   // 用于存储操作符
    stack<int> operands;     // 用于存储计算过程中的命题变项的真值
    operators.push('#');     // 在操作符堆栈中首先推入一个特殊字符 #，用于标记公式的结束
    string formula_with_end = logical_formula + "#"; // 将逻辑公式字符串 logical_formula 的末尾添加一个 #，确保循环能够遍历到最后
    for (char c : formula_with_end) {
        if (isalpha(c)) { // 处理命题变项
            // findProposition找改字符的编号，values存储其真值
            operands.push(values.at(findProposition(prop_set, c)));
        } 
        else if (c == '(') { // 左括号，直接入栈
            operators.push(c);
        } 
        else if (c == ')') { // 右括号，弹出运算符直到遇到左括号
            while (operators.top() != '(') {
                processStacks(operands, operators);  // 处理栈中的运算符
            }
            operators.pop();  // 弹出左括号
        } 
        else { // 处理运算符
            // 当操作符堆栈不为空，并且栈顶的运算符的优先级高于当前运算符 c 的优先级，且栈顶不为左括号时
            while (operators.top() != '(' && !operators.empty() && operator_priority[operators.top()] > operator_priority[c]) {
                processStacks(operands, operators);  // 处理栈中的运算符
            }
            operators.push(c); // 将当前运算符压入栈中
        }
    }
    return operands.top(); // 返回最终计算结果
}

// 处理栈中的运算符和操作数
void processStacks(stack<int>& values, stack<char>& operators) {
    char op = operators.top();
    operators.pop();
    if (op == '!') {// 单目
        int operand = values.top();
        values.pop();
        values.push(!operand);
    } 
	else {// 双目
        int right = values.top();
        values.pop();
        int left = values.top();
        values.pop();
        int result = 0;
        if (op == '&') 
			result = left & right;
        else if (op == '|') 
			result = left | right;
        else if (op == '^') 
			result = (!left) || right;
        else if (op == '~') 
			result = (left && right) || (!left && !right);
        values.push(result);
    }
}

int main() {
    // 初始化运算符优先级
    operator_priority['('] = 6;
    operator_priority[')'] = 6;
    operator_priority['!'] = 5;
    operator_priority['&'] = 4;
    operator_priority['|'] = 3;
    operator_priority['^'] = 2;
    operator_priority['~'] = 1;
    operator_priority['#'] = 0;

    // 欢迎界面
    cout << "***************************************\n";
    cout << "**         欢迎进入逻辑运算软件      **\n";
    cout << "**   (可运算真值表,主范式,支持括号)  **\n";
    cout << "**              用!表示非            **\n";
    cout << "**              用&表示与            **\n";
    cout << "**              用|表示或            **\n";
    cout << "**             用^表示蕴含           **\n";
    cout << "**             用~表示等值           **\n";
    cout << "***************************************\n";

    // 提取公式中的命题变项
    PropositionSetMap proposition_set; // int char
    string logical_formula;
	// 循环直到输入有效的逻辑公式
    while (true) {
        cout << endl << "请输入合法的逻辑命题公式: ";
        cin >> logical_formula;
        proposition_set = extractPropositions(logical_formula);
        if (!proposition_set.empty()) // 如果提取成功（非空），跳出循环
            break; // 输入有效，退出循环
        else {
            // 如果提取失败，提示用户重新输入
            cerr << "输入的公式无效，请重新输入。" << endl;
			cin.ignore(1024,'\n');
			continue;
        }
    }
    cout << "命题变项的数量为: " << proposition_set.size() << endl;
    cout << "真值表如下:" << endl;

    // 输出命题变项的列标题
    for (size_t i = 0; i < proposition_set.size(); ++i) {
        cout << proposition_set[i] << "\t";
    }
    cout << logical_formula << endl; // 输入表达式

    // 存储每种组合的计算结果
	int num = powerOfTwo(proposition_set.size());
    vector<int> truth_table_results(num);// 初始化大小为2的幂次

    // 遍历所有组合并计算公式结果
    for (int i = 0; i < num; ++i) {
        TruthValueMap binary_values = generateBinaryValues(proposition_set.size(), i);
        // 输出命题变项的取值
        for (size_t j = 0; j < binary_values.size(); ++j) {
            cout << binary_values[j] << "\t";
        }
        // 计算公式的值并存储
        truth_table_results[i] = evaluateFormula(logical_formula, proposition_set, binary_values);
        cout << truth_table_results[i] << endl;
    }


    // 主析取范式（DNF）：是所有公式为 true 的行对应的“或”的组合（即析取形式）
    //  主合取范式（CNF）：是所有公式为 false 的行对应的“与”的组合（即合取形式）
    // 输出主析取范式
    cout << "主析取范式: ";
    bool first_term = true;// first_term 用于控制是否在输出项之间加上运算符 " \\/ "
    for (size_t i = 0; i < truth_table_results.size(); ++i) {
        if (truth_table_results[i] == 1) {
            if (!first_term) cout << " \\/ ";
            cout << "m<" << i << ">";
            first_term = false;
        }
    }
    if (first_term) 
        cout << "0";
    cout << endl;

    // 输出主合取范式
    cout << "主合取范式: ";
    first_term = true;
    for (size_t i = 0; i < truth_table_results.size(); ++i) {
        if (truth_table_results[i] == 0) {
            if (!first_term) cout << " /\\ ";
            cout << "M<" << i << ">";
            first_term = false;
        }
    }
    if (first_term) 
        cout << "1";
    cout << endl;

    return 0;
}
