#include <iostream>
#include <vector>
using namespace std;

// 封装类避免传参
class ImageStructure {
private:
    vector<vector<int>> matrix;

    // 判断子矩阵是否全为 0 或 1 ------ 累加后的值
    bool is_zero_or_one(int row, int col, int n) {
        int sum = 0;
        for (int i = row; i < row + n; i++) {
            for (int j = col; j < col + n; j++) {
                sum += matrix[i][j];
            }
        }
        return (sum == 0 || sum == n * n);
    }

    // 递归计算结构度
    // 结构是从某一点开始扩展n维
    int solve(int row, int col, int n) {
        if (n == 1) 
            return 1;
        if (is_zero_or_one(row, col, n)) 
            return 1;
        int n1 = solve(row, col, n / 2); // 左上
        int n2 = solve(row, col + n / 2, n / 2); // 右上
        int n3 = solve(row + n / 2, col, n / 2); // 左下
        int n4 = solve(row + n / 2, col + n / 2, n / 2); // 右下
        return n1 + n2 + n3 + n4 + 1;
    }

public:
    // 构造函数：传入矩阵
    ImageStructure(const vector<vector<int>> &mat) : matrix(mat) {}

    // 对外提供接口
    int computeStructure() {
        int N = matrix.size();
        return solve(0, 0, N);
    }
};

int main() {
    int N;
    cout << "请输入N的大小（矩阵的维度）" << endl;
    cin >> N;
    cout << "请输入图像所对应的像素点矩阵" << endl;
    vector<vector<int>> mat(N, vector<int>(N));
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            cin >> mat[i][j];
        }
    }

    ImageStructure solver(mat);
    int result = solver.computeStructure();
    cout << "该矩阵结构度为：" << result << endl;

    return 0;
}
