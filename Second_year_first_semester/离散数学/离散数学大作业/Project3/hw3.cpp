#include <iostream>
#include <vector>
using namespace std;

class RelationMatrix {
public:
	vector<vector<int>> matrix;
	// 构造函数 接受一个关系矩阵
	RelationMatrix(const vector<vector<int>>& m):matrix(m){}
	void reflexiveClosure();						// 自反闭包
	void symmetricClosure();						// 对称闭包
	void transitiveClosure();						// 传递闭包方法调用
	void transitiveClosure_1();						// 解法1
	void transitiveClosure_2();						// 解法2
	void print();
};

void initialization(vector<vector<int>> &m);
void menu(RelationMatrix &m);

int main() 
{
	//标语
	cout<<"*******************************************\n";  //标语
	cout<<"**                                       **\n";
	cout<<"**        欢迎进入关系的自反、对称       **\n";
	cout<<"**           和传递闭包求解程序          **\n";
	cout<<"**                                       **\n";
	cout<<"*******************************************\n";
	//创造关系矩阵
	vector<vector<int>> matrix_input;
	initialization(matrix_input);
	RelationMatrix relationMatrix(matrix_input);//初始化类
	menu(relationMatrix);
	while (1)
	{
        cin.ignore(1024,'\n');
		cout << "输入q退出，输入c继续" << endl;
		int ch;
		ch = getchar();
		if(ch == 'c'){
			matrix_input.clear();
			initialization(matrix_input);
			RelationMatrix relationMatrix(matrix_input);//初始化类
			menu(relationMatrix);
		}
		else{
			if(ch == 'q') 
				break;
			else
			 	continue;
		}
	}
	return 0;
}

//存储关系矩阵，选择求解的闭包
void initialization(vector<vector<int>> &m)
{
	int order = -1;//矩阵的阶数
    while(1){
        cout << "请输入关系矩阵的阶数n:";
	    cin >> order;
	    if(order < 0 || cin.fail()){
		    cout << "输入有误，请重新输入！" << endl;
            cin.clear();
            cin.ignore(1024,'\n');
		    continue;  //返回，重新输入
	    }
		//初始化矩阵大小
		m.resize(order, vector<int>(order));  //初始化为 order * order 的二维矩阵
		break;
    }
//输入关系矩阵
retry:
	cout << "请输入关系矩阵:" << endl;
	for(int i = 0; i < order; i++)
	{
		cout << "请输入矩阵的第" << i + 1 << "行元素(元素以空格分隔):";
		for(int j = 0; j < order; j++){
			cin >> m[i][j]; 
			if(cin.fail()){
				cout << "输入错误，请重新输入" << endl;
				cin.clear();
				cin.ignore(1024,'\n');
				m.clear();
				goto retry;
			}
		}
	}
}

void menu(RelationMatrix &m)
{
	int select = -1;//选项
	while(1){
        cout << "输入对应序号选择算法：l:自反闭包 2:对称闭包 3:传递闭包 4:退出" << endl;
		cin >> select;  //算法编号
	    if(select < 1 || select > 4 || cin.fail()){
		    cout << "输入有误，请重新输入！" << endl;
            cin.clear();
            cin.ignore(1024,'\n');
		    continue;  //返回，重新输入
	    }
		break;
    }
	switch(select)
	{
		case 1:
			m.reflexiveClosure(); 
			break;  //l:自反闭包
		case 2:
			m.symmetricClosure();
			break;  //2:对称闭包
		case 3:
		 	m.transitiveClosure();
			break;  //3:传递闭包
		case 4:
			exit(1);
			break;  //4:退出
	}
	cout << "闭包结果为：" << endl;
	m.print();
}

void RelationMatrix::reflexiveClosure()
{
	//使关系矩阵对角线元素均为1即得其自反闭包）M=M+E逻辑加即可
	for (size_t i = 0; i < matrix.size(); i++) { 
		matrix[i][i] = 1; 
	}
}

void RelationMatrix::symmetricClosure()
{
	//遍历关系矩阵的所有元素，如果(i, j)为1，则设置(j, i)也为1，以实现对称性
	for (size_t i = 0; i < matrix.size(); i++) {
		for (size_t j = 0; j < matrix.size(); j++) {
			if (matrix[i][j] == 1) {
				matrix[j][i] = 1;
			}
		}
	}
}

void RelationMatrix::transitiveClosure()
{
	
	int type = -1;//矩阵的阶数
    while(1){
        cout << "请输入传递闭包的解法：1--图解 2--定义解（输入1或2）" << endl;
	    cin >> type;
	    if(type < 1 || type > 2 || cin.fail()){
		    cout<<"输入有误，请重新输入！"<<endl;
            cin.clear();
            cin.ignore(1024,'\n');
		    continue;  //返回，重新输入
	    }
		break;
    }
	switch (type)
	{
	case 1:
		transitiveClosure_1();
		break;
	case 2:
		transitiveClosure_2();
		break;
	default:
		break;
	}
}

void RelationMatrix::transitiveClosure_1()
{
	for (size_t k = 0; k < matrix.size(); k++) {
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
				// 如果存在路径从 i 到 j 或者通过 k，则(i, j)为1，创建一条路
				if (matrix[i][k] && matrix[k][j]) {
					matrix[i][j] = 1;
				}
			}
		}
	}
}

void RelationMatrix::transitiveClosure_2()
{
	bool flag=0;
	vector<vector<int>> t(matrix.size(), vector<int>(matrix.size())), temp(matrix.size(), vector<int>(matrix.size())), 
						power(matrix.size(), vector<int>(matrix.size())), compare(matrix.size(), vector<int>(matrix.size()));
	//对于各个变量初始化
	for (size_t i = 0; i < matrix.size(); i++) {
		for (size_t j = 0; j < matrix.size(); j++) {
			power[i][j] = 0;  //power：存放M^n结果的数组
			t[i][j] = matrix[i][j];  //t：存放每次加上去的结果的数组
			compare[i][j] = matrix[i][j];  //compare：存放前一次+M^n的结果，用于确认是否需要继续循环
			temp[i][j] = matrix[i][j];  //temp：存储上一回power，即M^(n-1)
		}
	}
	//进行Mt=M+M^2+M^3+…的计算
	while(flag==0)
	{
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
			power[i][j] = 0;//每次循环时候初始化为0
			}
		}
		//计算M^n
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
				for (size_t h = 0; h < matrix.size(); h++) {
					//power为这一轮的M^n
					//temp实际等于上一回power，即M^(n-1)
					power[i][j] = power[i][j] || (temp[i][h] && matrix[h][j]);  //compare实际等于上一回power，即M^(n-1)；s2为M
				}
			}
		}
		//将此轮M^n存入compare，计算累加和t
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
				temp[i][j] = power[i][j];  //temp完全复制此轮power（即M^n）
				t[i][j] = t[i][j] || power[i][j];  //t为累加结果，Mt=M+M^2+M^3+……+M^n
			}
		}
		flag=1;  //将flag改为1，在接下来判断中只要发现t和compare有一个元素不同则flag=0，即需要继续循环
		//判断是否需要继续循环
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
				//通过t与compare是否相等的判断，判断M^n是否达到了有限种
				if(t[i][j]!=compare[i][j]){ //compare为M+M^2+……+M^(n-1)
					flag=0;  //flag=1表示有限项M的幂均已涵盖，不必要继续循环
					break;
				}
			}
		}
		//将本轮累加结果值t赋值给compare，在下一轮中可以对比
		for (size_t i = 0; i < matrix.size(); i++) {
			for (size_t j = 0; j < matrix.size(); j++) {
				compare[i][j]=t[i][j];  //compare为上一轮加完后t的值
			}
		}
	}
	for (size_t i = 0; i < matrix.size(); i++) {
		for (size_t j = 0; j < matrix.size(); j++) {	
			matrix[i][j] = t[i][j];
		}
	}
}

void RelationMatrix::print()
{
	for (size_t i = 0; i < matrix.size(); i++) {
		for (size_t j = 0; j < matrix.size(); j++) {	
			cout << matrix[i][j] << " ";
		}
		cout << endl;
	}
}
