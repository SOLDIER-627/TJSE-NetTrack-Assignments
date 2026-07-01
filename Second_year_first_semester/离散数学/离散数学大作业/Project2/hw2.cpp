#include <iostream>
using namespace std;

int main()
{
	int A,B,C,D,E;
	// 五重循环穷举可能性
	for (A = 0; A <= 1; A++)
		for (B = 0; B <= 1; B++)
			for (C = 0; C <= 1; C++)
				for (D = 0; D <= 1; D++)
					for (E = 0; E <= 1; E++)
						if ((A || B) && (!A || C) && (!D || E) && (D || !C) && !E) { 
							// 命题成立
							cout << "A = " << A << ", B = " << B << endl;
							if (A == 1) 
								cout << "A偷了手表" << endl;
							if (B == 1) 
								cout << "B偷了手表" << endl;
							break;
						}
	return 0;
}