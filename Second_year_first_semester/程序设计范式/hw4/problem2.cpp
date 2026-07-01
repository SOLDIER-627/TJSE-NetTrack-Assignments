//g++编译
#include <iostream>
using namespace std;

#define MATRIX_SIZE 4

class matrix
{
private:
    float m[MATRIX_SIZE][MATRIX_SIZE];
public:
    // 默认构造函数
    matrix(){}

    void input(){
        while(1){
            cout <<"请输入"<<MATRIX_SIZE<<"X"<<MATRIX_SIZE<<"矩阵:"<<endl;
            for(int i = 0; i < MATRIX_SIZE; i++){
                for(int j = 0; j < MATRIX_SIZE; j++){
                    cin >> m[i][j];
                }
            }
            if(cin.fail()){
                cout << "输入错误，请重新输入" << endl;
                // 清除输入错误的状态
                cin.clear();
                // 丢弃输入缓冲区中的无效内容
                cin.ignore(1024, '\n');
                continue;
            }
            break;
        }
    }

    // 接受数组构造函数
    matrix(float array[MATRIX_SIZE][MATRIX_SIZE]){
        for(int i = 0; i < MATRIX_SIZE; i++){
            for(int j = 0; j < MATRIX_SIZE; j++){
                m[i][j] = array[i][j];
            }
        }
    }

    void print(){
        for(int i = 0; i < MATRIX_SIZE; i++){
            for(int j = 0; j < MATRIX_SIZE; j++){
                cout << m[i][j] << " ";
            }
            cout << endl;
        }
    }

    matrix operator+(const matrix &t){
        matrix temp;
        for(int i = 0; i < MATRIX_SIZE; i++){
            for(int j = 0; j < MATRIX_SIZE; j++){
                temp.m[i][j] = this->m[i][j] + t.m[i][j];
            }
        }
        return temp;
    }

    // temp[i][j]的元素是通过A的第i行和B的第j列的点积计算得到的
    matrix operator*(const matrix &t) {
        matrix temp;  // 存储结果矩阵
        for (int row = 0; row < MATRIX_SIZE; row++) {
            for (int col = 0; col < MATRIX_SIZE; col++) {
                temp.m[row][col] = 0;  // 初始化每个元素为0
                for (int k = 0; k < MATRIX_SIZE; k++) {
                    temp.m[row][col] += this->m[row][k] * t.m[k][col];  // 累加对应的乘积
                }
            }
        }
        return temp;
    }

    // &表示返回一个对当前矩阵对象的引用,支持链式操作
    matrix& operator+=(const matrix &t){
        for(int i = 0; i < MATRIX_SIZE; i++){
            for(int j = 0; j < MATRIX_SIZE; j++){
                m[i][j] = this->m[i][j] + t.m[i][j];
            }
        }
        return *this;
    }
    // 下标运算符 修改矩阵元素
    float& operator()(int row, int col){
        return m[row][col];
    }
    // 下标运算符 常量版本
    float operator()(int row, int col)const{
        return m[row][col];
    }
};

int main()
{
    matrix a; 
    cout << "初始化矩阵a的元素：" << endl;
    a.input();
    cout << "矩阵a：" << endl;
    a.print();  // 打印矩阵 a
    
    // 矩阵 b
    // float arr[MATRIX_SIZE][MATRIX_SIZE] = {
    //     {1, 1, 1, 1},
    //     {1, 1, 1, 1},
    //     {1, 1, 1, 1},
    //     {1, 1, 1, 1}
    // };
    float arr[MATRIX_SIZE][MATRIX_SIZE] = {
        {1, 2, 3, 4},
        {5, 6, 7, 8},
        {9, 10, 11, 12},
        {13, 14, 15, 16}
    };
    matrix b(arr);
    cout << "矩阵b:" << endl;
    b.print();  // 打印矩阵 b
    
    // 矩阵加法
    matrix c = a + b;
    cout << "矩阵a + b:" << endl;
    c.print();  // 打印 a + b
    
    // 矩阵乘法
    matrix d = a * b;
    cout << "矩阵a * b:" << endl;
    d.print();  // 打印 a * b
    
    // += 操作符
    a += a += b;
    cout << "矩阵a += a += b 后的矩阵 a:" << endl;
    a.print();  // 打印更新后的 a
    
    // 使用下标运算符访问和修改元素
    cout << "矩阵a[2][2] 的值: " << a(2, 2) << endl;
    a(2, 2) = 100;  // 修改 a[2][2] 的值
    cout << "修改后的矩阵 a:" << endl;
    a.print();  // 打印修改后的 a
    
    return 0;
}

