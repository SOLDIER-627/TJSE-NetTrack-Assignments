#include <iostream>
#include <vector>
#include <algorithm>
#include <iomanip>
using namespace std;

#define MAX_LEN 100// 常量宏定义：最大前缀码长度

// 定义树节点结构
class TreeNode {
public:
    int weight;// 节点存储的频率（权重）
    TreeNode* left_node;// 左子树
    TreeNode* right_node;// 右子树

    // 构造函数初始化节点
    TreeNode(int n) : weight(n), left_node(nullptr), right_node(nullptr) {}
};

vector<TreeNode*> tree_nodes; // 存储树节点
char prefix_code[MAX_LEN];// 存储生成的前缀码

// 初始化叶子节点
void init_nodes(const vector<int>& frequencies) {
    tree_nodes.clear();  // 清空 tree_nodes

    for (int freq : frequencies) {
        tree_nodes.push_back(new TreeNode(freq));  // 创建叶子节点
    }
}

// 按照频率（weight）升序排列树节点
void sort_tree_nodes() {
    sort(tree_nodes.begin(), tree_nodes.end(), [](TreeNode* a, TreeNode* b) {
        return a->weight < b->weight;  // 按照weight值升序排序
    });
}

// 构建最优二叉树（霍夫曼树）
TreeNode* construct_tree(const vector<int>& frequencies) {
    // 初始化叶子节点
    init_nodes(frequencies);
    // 对所有节点按频率进行升序排序
    sort_tree_nodes();
    // 不断构建非叶子节点
    while (tree_nodes.size() > 1) {
        // 创建新的非叶子节点，其频率为两个最小频率节点的和
        TreeNode* parent = new TreeNode(tree_nodes[0]->weight + tree_nodes[1]->weight);
        
        // 将两个最小频率的节点作为左右子树
        parent->left_node = tree_nodes[0];
        parent->right_node = tree_nodes[1];
        
        // 移除已处理的两个节点，加入新的非叶子节点
        tree_nodes.erase(tree_nodes.begin(), tree_nodes.begin() + 2);
        tree_nodes.push_back(parent);
        
        // 重新排序
        sort_tree_nodes();
    }

    return tree_nodes[0];  // 返回根节点
}

// 前序遍历生成前缀码
void generate_prefix_code(TreeNode* node, int depth, char direction) {
    // 根据深度depth去输出长度能使所有前缀码共用相同的数组
    if (node != nullptr) {
        // 根据当前方向决定是生成'0'还是'1'
        prefix_code[depth] = (direction == '1') ? '0' : '1';
        
        if (node->left_node == nullptr && node->right_node == nullptr) {
            // 如果是叶子节点，输出前缀码
            cout << setw(2) << left << node->weight << ": ";
            // 多输出一个0的原因是根节点也被赋值为0，所以要从i=1开始输出
            for (int i = 1; i <= depth; ++i) {
                cout << prefix_code[i];  // 输出当前前缀码
            }
            cout << endl;
        }
        // 递归遍历左子树和右子树
        generate_prefix_code(node->left_node, depth + 1, '1');
        generate_prefix_code(node->right_node, depth + 1, 'r');
    }
}

int main() {
    int num_nodes;
    while(1){
        cout << "请输入节点个数: ";
        cin >> num_nodes;
        if(cin.fail() || num_nodes <= 0){
            cout << "输入错误，请重新输入" << endl;
            cin.clear();
            cin.ignore(1024,'\n');
            continue;
        }
        break;
    }

    vector<int> frequencies(num_nodes);
    cout << "请输入节点的频率(以空格分隔): ";
    for (int i = 0; i < num_nodes; ++i) {
        cin >> frequencies[i];  // 输入每个节点的频率
    }

    // 构建最优二叉树
    TreeNode* root = construct_tree(frequencies);
    
    // 初始化前缀码数组
    fill(begin(prefix_code), end(prefix_code), 0);
    
    // 生成并输出前缀码
    generate_prefix_code(root, 0, '1');
    
    return 0;
}
