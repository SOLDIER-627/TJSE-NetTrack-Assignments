//注：本作业vscode编写，g++编译运行，结果有出入请谅解
#include <iostream>
#include <cmath>
#include <vector>
#include <unordered_map>
#include <optional>
#include <array>
#include <future>
#include <boost/multiprecision/cpp_int.hpp>

/**
 * 使用模板递归计算 Fibonacci 数列的编译期常量值。
 * 该实现通过模板元编程，在编译时计算 Fibonacci 数列值。
 *
 * @tparam N Fibonacci 数列的索引值。
*/
template<int N, typename = std::enable_if_t<(N >= 0)>>
struct Fibonacci {
    static constexpr long long value = Fibonacci<N - 1>::value + Fibonacci<N - 2>::value;
};

/**
 * 模板特化：Fibonacci<0> 返回 0。
 */
template<>
struct Fibonacci<0> {
    static constexpr long long value = 0;
};

/**
 * 模板特化：Fibonacci<1> 返回 1。
 */
template<>
struct Fibonacci<1> {
    static constexpr long long value = 1;
};

void menu();
int fibonacci_recursive(int n);
int fibonacci_iterative(int n);
int fibonacci_dp(int n);
long long fibonacci_matrix(int n);
long long fibonacci_memoization(int n, std::unordered_map<int, long long>& memo);
std::optional<long long> fibonacci_safe(int n);
constexpr long long fibonacci_constexpr(int n);
long long fibonacci_parallel(int n);
boost::multiprecision::cpp_int fibonacci_bigint(int n);
int fibonacci_10(int n);
double my_fibonacci(int n);

int main()
{
    menu();
    return 0;
}

//菜单
void menu()
{
    std::cout << "请输入数字i,来计算fibonacci中第i个元素的值" << std::endl;
    int i;
    while (1) {
        std::cin >> i;
        if (i < 1 || std::cin.fail()) {
            std::cin.ignore(1024, '\n');
            std::cin.clear();
            std::cout << "输入错误，请重新输入" << std::endl;
            continue;
        }
        break;
    }

    std::cout << "请输入数字0-10来选择不同的fibonacci实现函数（0为自制实现）" << std::endl;
    int input;
    while (1) {
        std::cin >> input;
        if (input > 10 || input < 0 || std::cin.fail()) {
            std::cin.ignore(1024, '\n');
            std::cin.clear();
            std::cout << "输入错误，请重新输入" << std::endl;
            continue;
        }
        break;
    }

    // 初始化哈希表
    std::unordered_map<int, long long> memo;
    // result
    std::optional<long long> result = fibonacci_safe(i);
    // 在编译时计算 Fibonacci(5)
    constexpr long long fib_5 = Fibonacci<5>::value; 
    switch (input)
    {
        case 1:
            std::cout << "Fibonacci(i) = " << fibonacci_recursive(i) << std::endl;
            break;
        case 2:
            std::cout << "Fibonacci(i) = " << fibonacci_iterative(i) << std::endl;
            break;
        case 3:
            std::cout << "Fibonacci(i) = " << fibonacci_dp(i) << std::endl;
            break;
        case 4:
            std::cout << "Fibonacci(i) = " << fibonacci_matrix(i) << std::endl;
            break;
        case 5:
            std::cout << "Fibonacci(i) = " << fibonacci_memoization(i, memo) << std::endl;
            break;
        case 6:
            if (result) // 检查是否有值
                std::cout << "Fibonacci(i) = " << *result << std::endl; // 输出值
            break;
        case 7:
            std::cout << "Fibonacci(i) = " << fibonacci_constexpr(i) << std::endl;
            break;
        case 8:
            std::cout << "Fibonacci(i) = " << fibonacci_parallel(i) << std::endl;
            break;
        case 9:
            std::cout << "Fibonacci(i) = " << fibonacci_bigint(i) << std::endl;
            break;
        case 10:
            std::cout << "使用用例：" << std::endl;
            std::cout << "Fibonacci(5) = " << fib_5 << std::endl; 
            break;
        case 0:
            std::cout << "Fibonacci(i) = " << static_cast<int>(my_fibonacci(i)) << std::endl;
            break;
        default:
            break;
    }
}

/**
 * 递归计算 Fibonacci 数列的第 n 个元素。
 * 该实现使用递归，计算较大的 n 时效率较低。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
int fibonacci_recursive(int n) {
    if (n <= 1) return n;
    // 递归计算 n-1 和 n-2 位置的值
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2);
}

/**
 * 使用迭代方法计算 Fibonacci 数列的第 n 个元素。
 * 通过减少递归，显著提高性能并降低内存使用。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
int fibonacci_iterative(int n) {
    if (n <= 1) return n;
    int a = 0, b = 1, temp;
    // 通过迭代方式计算每个 Fibonacci 值
    for (int i = 2; i <= n; ++i) {
        temp = a + b;
        a = b;
        b = temp;
    }
    return b;
}


/**
 * 使用动态规划方法计算 Fibonacci 数列的第 n 个元素。
 * 通过缓存中间结果避免重复计算，提升计算效率。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
int fibonacci_dp(int n) {
    if (n <= 1) return n;
    // 用于保存每个位置的 Fibonacci 数值
    std::vector<int> dp(n + 1, 0);
    dp[1] = 1;
    // 通过迭代填充每个位置的值
    for (int i = 2; i <= n; ++i) {
        dp[i] = dp[i - 1] + dp[i - 2];
    }
    return dp[n];
}

/**
 * 辅助函数：计算 2x2 矩阵乘法。
 *
 * @param a 左矩阵。
 * @param b 右矩阵。
 * @return 矩阵乘积。
 */
std::array<std::array<long long, 2>, 2> matrix_multiply(
    const std::array<std::array<long long, 2>, 2>& a,
    const std::array<std::array<long long, 2>, 2>& b) {
    std::array<std::array<long long, 2>, 2> result = { {0} };
    for (int i = 0; i < 2; ++i)
        for (int j = 0; j < 2; ++j)
            for (int k = 0; k < 2; ++k)
                result[i][j] += a[i][k] * b[k][j];
    return result;
}

/**
 * 使用矩阵快速幂法计算 Fibonacci 数列的第 n 个元素。
 * 矩阵幂算法能在对数时间内计算 Fibonacci 数列，非常适合大规模计算。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
long long fibonacci_matrix(int n) {
    if (n <= 1) return n; // 边界条件处理
    // 双重大括号初始化
    std::array<std::array<long long, 2>, 2> base = { {{1, 1}, {1, 0}} }; // 基础矩阵,用于表示 Fibonacci 数列的递推关系
    std::array<std::array<long long, 2>, 2> result = { {{1, 0}, {0, 1}} }; // 单位矩阵
    n--;
    // 快速幂：逐步减少 n 直到为 0
    /*
      while 循环用于实现快速幂的算法：
      如果 n 是奇数（n & 1 为真），则将当前的 result 矩阵与 base 矩阵相乘。
      然后，将 base 矩阵自身平方，以便在下次迭代中使用。
      最后，将 n 右移一位，相当于将 n 除以 2。
    */
    while (n > 0) {
        if (n & 1) result = matrix_multiply(result, base); // 结果更新
        base = matrix_multiply(base, base); // 基础矩阵平方
        n >>= 1; // 右移，n 除以 2
    }
    return result[0][0]; // 返回 Fibonacci 数列的第 n 个元素
}



/**
 * 使用递归加备忘录法计算 Fibonacci 数列的第 n 个元素。
 * 通过保存中间结果减少重复递归，提高效率。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @param memo 保存中间计算结果的哈希表。
 * @return Fibonacci 数列的第 n 个元素。
 */
long long fibonacci_memoization(int n, std::unordered_map<int, long long>& memo) {
    if (n <= 1) return n;
    // 如果 memo 已经包含第 n 个元素，直接返回
    if (memo.find(n) != memo.end()) return memo[n];
    // 递归计算，并存储结果到 memo
    memo[n] = fibonacci_memoization(n - 1, memo) + fibonacci_memoization(n - 2, memo);
    return memo[n];
}


/**
 * 计算 Fibonacci 数列的第 n 个元素，且支持负数处理。
 * 如果输入 n 为负数，返回空值 (nullopt)。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素，或 nullopt（当 n 为负数时）。
 */
std::optional<long long> fibonacci_safe(int n) {
    if (n < 0) return std::nullopt; // 负数输入处理
    if (n <= 1) return n; // 基本情况

    long long a = 0, b = 1, temp; // 初始化前两个 Fibonacci 数

    for (int i = 2; i <= n; ++i) {
        temp = a + b; // 计算当前 Fibonacci 值
        a = b; // 更新前一个值
        b = temp; // 更新当前值
    }
    return b; // 返回第 n 个 Fibonacci 值
}

/**
 * 使用 constexpr 计算 Fibonacci 数列的第 n 个元素。
 * 该函数在编译时就可以计算结果，对于小规模的 n 有优势。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
constexpr long long fibonacci_constexpr(int n) {
    if (n <= 1) return n;
    long long a = 0, b = 1;
    // 迭代计算 Fibonacci 值
    for (int i = 2; i <= n; ++i) {
        long long temp = a + b;
        a = b;
        b = temp;
    }
    return b;
}


/**
 * 使用并行计算 Fibonacci 数列的第 n 个元素。
 * 该实现适用于多核处理器，可以并行化递归调用。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素。
 */
long long fibonacci_parallel(int n) {
    if (n <= 1) return n;
    // 使用 std::async 进行并行递归计算
    auto future = std::async(std::launch::async, fibonacci_parallel, n - 2);
    long long result = fibonacci_parallel(n - 1);
    return result + future.get(); // 等待并获取 n-2 的结果
}


/**
 * 使用大整数类型计算 Fibonacci 数列的第 n 个元素。
 * 适用于需要计算非常大规模的 Fibonacci 数值的场景。
 *
 * @param n 计算 Fibonacci 数列的第 n 个位置。
 * @return Fibonacci 数列的第 n 个元素，以大整数形式返回。
 */
boost::multiprecision::cpp_int fibonacci_bigint(int n) {
    if (n <= 1) return n;
    boost::multiprecision::cpp_int a = 0, b = 1, temp;
    // 迭代计算 Fibonacci 大数值
    for (int i = 2; i <= n; ++i) {
        temp = a + b;
        a = b;
        b = temp;
    }
    return b;
}

double my_fibonacci(int n)
{
    const double phi = (1 + std::sqrt(5)) / 2;
    const double psi = (1 - std::sqrt(5)) / 2;

    return (std::pow(phi, n) - std::pow(psi, n)) / std::sqrt(5);
}