#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct ralation{
	char first;
	char second;
	ralation(char f,char s):first(f),second(s){}
};

template<typename T>
void warshall(vector<vector<T>> &m){
	for (size_t k = 0; k < m.size(); k++) {
		for (size_t i = 0; i < m.size(); i++) {
			for (size_t j = 0; j < m.size(); j++) {
				// 如果存在路径从 i 到 j 或者通过 k，则(i, j)为1，创建一条路
				if (m[i][k] && m[k][j]) {
					m[i][j] = 1;
				}
			}
		}
	}
}


void toRelationshipMatrix(vector<vector<bool>> &m, vector<ralation>* r, const char* A) {
    int N = m.size();  // 矩阵大小
    for (const ralation &rel : *r) { // 遍历二元关系
        char first = rel.first;
        char second = rel.second;
        // 找到两个元素在集合中的索引
        int x = -1, y = -1;
        for (int i = 0; i < N; i++) {
            if (A[i] == first) 
				x = i;
            if (A[i] == second) 
				y = i;
        }
        // 如果找到合法索引，则更新关系矩阵
        if (x != -1 && y != -1) {
            m[x][y] = true;
        }
    }
}

void print_matrix(const vector<vector<bool>> &m, const char* A) {
    cout << "求得 R 的传递闭包为：" << endl;
    cout << "t(R) = { ";
    int N = m.size();  // 矩阵大小
    bool isFirst = true;  // 用于控制逗号输出
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            if (m[i][j]) { 
                if (!isFirst) {
                    cout << ", ";
                }
                cout << "<" << A[i] << ", " << A[j] << ">";
                isFirst = false;
            }
        }
    }
    cout << " }" << endl;
}

void CollectionTransitiveClosure()
{
	cout << "请输入集合中的元素个数" << endl;
	int N;
	while(1){
		cin >> N;
		if(cin.fail() || N < 0){
			cout << "输入错误，请重新输入" << endl;
			cin.clear();
			cin.ignore(1024,'\n');
			continue;
		}
		break;
	}
	// 输入集合
retry:
	cout << "请依此输入集合中的" << N << "个元素（例如：a b c...）" << endl;
	char* set_A = new char[N];
	for(int i = 0; i < N; i++){
		cin >> set_A[i];
	}
	if(cin.fail()){
		cout << "输入错误，请重新输入" << endl;
		cin.clear();
		cin.ignore(1024,'\n');
		goto retry;
	}

	// 输入二元关系
	vector<ralation>* rala = new vector<ralation>;
	cout << "请输入二元关系中的元素个数：";
	int NN;
	while(1){
		cin >> NN;
		if(cin.fail() || NN < 1){
			cout << "输入错误，请重新输入" << endl;
			cin.clear();
			cin.ignore(1024,'\n');
			continue;
		}
		break;
	}
	cout << "请依此输入" << NN << "个二元关系（一行一对）" << endl;
	for(int i = 0; i < NN; i++){
		char f, s;
		cin >> f >> s;
		ralation temp(f,s);
		rala->push_back(temp);
	}
	vector<vector<bool>> relationship_matrix(N,vector<bool>(N,0));
	toRelationshipMatrix(relationship_matrix,rala,set_A);
	warshall(relationship_matrix);
	print_matrix(relationship_matrix,set_A);
	delete rala;
	delete set_A;
}

void MatrixTransitiveClosure()
{
	int order;//矩阵的阶数
    while(1){
        cout << "请输入关系矩阵的阶数n:";
	    cin >> order;
	    if(order < 0 || cin.fail()){
		    cout << "输入有误，请重新输入！" << endl;
            cin.clear();
            cin.ignore(1024,'\n');
		    continue;  //返回，重新输入
	    }
		break;
    }
	vector<vector<int>> matrix(order,vector<int>(order,0));
//输入关系矩阵
retry:
	cin.clear();
	cin.ignore(1024,'\n');
	cout << "请输入关系矩阵:" << endl;
	for(int i = 0; i < order; i++)
	{
		cout << "请输入矩阵的第" << i + 1 << "行元素(元素以空格分隔):";
		for(int j = 0; j < order; j++){
			cin >> matrix[i][j]; 
			if(cin.fail() || matrix[i][j] < 0 || matrix[i][j] > 1){
				cout << "输入错误，请重新输入" << endl;
				matrix.clear();
				goto retry;
			}
		}
	}

	warshall(matrix);
	cout << "所求传递闭包为：" << endl;
	for (size_t i = 0; i < matrix.size(); i++) {
		for (size_t j = 0; j < matrix.size(); j++) {	
			cout << matrix[i][j] << " ";
		}
		cout << endl;
	}
}



void menu()
{
	//标语
	cout <<"*******************************************\n";  //标语
	cout <<"**                                       **\n";
	cout <<"**          欢迎进入Warshll算法          **\n";
	cout <<"**           传递闭包求解程序            **\n";
	cout <<"**                                       **\n";
	cout <<"*******************************************\n";
	cout << "请输入1或2选择求解类型：" << endl;
	cout << "1.输入集合中的元素及其关系求传递闭包" << endl;
	cout << "2.输入关系矩阵求传递闭包" << endl;
	int input;
	while(1){
		cin >> input;
		if(cin.fail() || input < 1 || input > 2 ){
			cout << "输入错误，请重新输入" << endl;
			cin.clear();
			cin.ignore(1024,'\n');
			continue;
		}
		break;
	}
	switch (input)
	{
	case 1:
		CollectionTransitiveClosure();
		break;
	case 2:
		MatrixTransitiveClosure();
		break;
	default:
		break;
	}
}

int main()
{
	menu();
	return 0;
}