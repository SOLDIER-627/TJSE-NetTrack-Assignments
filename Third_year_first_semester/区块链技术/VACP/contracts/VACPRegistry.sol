// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title VACPRegistry
 * @notice Registry for AI tasks in the Verifiable AI Compute Protocol
 * @dev Manages task registration, result submission, and status tracking
 */
contract VACPRegistry {
    // ============ Structs ============
    
    struct Task {
        bytes32 taskHash;           // Hash of AI model + task definition
        address submitter;          // Address that registered the task
        uint256 stakeAmount;        // Staked amount in wei
        TaskStatus status;          // Current status
        uint256 createdAt;          // Block timestamp
        bytes32 resultHash;         // Hash of the result (if submitted)
        address resultSubmitter;    // Address that submitted the result
        uint256 resultSubmittedAt; // Timestamp when result was submitted
    }
    
    enum TaskStatus {
        Registered,     // Task registered, waiting for execution
        Executed,       // Result submitted
        Challenged,     // Result is being challenged
        Settled        // Challenge settled
    }
    
    // ============ State Variables ============
    
    mapping(uint256 => Task) public tasks;
    uint256 public taskCount;
    address public judgeContract;
    
    uint256 public constant CHALLENGE_PERIOD = 7 days;  // 挑战期：7天
    
    // ============ Events ============
    
    event TaskRegistered(
        uint256 indexed taskId,
        bytes32 indexed taskHash,
        address indexed submitter,
        uint256 stakeAmount
    );
    
    event ResultSubmitted(
        uint256 indexed taskId,
        bytes32 indexed resultHash,
        address indexed submitter
    );
    
    event TaskStatusUpdated(
        uint256 indexed taskId,
        TaskStatus newStatus
    );
    
    // ============ 新增调试事件 ============
    event DebugTransferStake(
        uint256 indexed taskId,
        address indexed judgeContract,
        uint256 stakeAmount,
        uint8 status,
        string message
    );
    
    event ReceivedETH(
        address indexed sender,
        uint256 amount
    );

    // ============ Modifiers ============
    
    modifier validTaskId(uint256 taskId) {
        require(taskId < taskCount, "Invalid task ID");
        _;
    }
    
    modifier onlyJudge() {
        require(msg.sender == judgeContract, "Only judge can call");
        _;
    }
    
    // ============ Functions ============
    
    /**
     * @notice Register a new AI task
     * @param taskHash Hash of the AI model and task definition
     * @return taskId The ID of the newly registered task
     */
    function registerTask(bytes32 taskHash) external payable returns (uint256) {
        require(msg.value > 0, "Must stake some amount");
        require(taskHash != bytes32(0), "Invalid task hash");
        
        uint256 taskId = taskCount;
        tasks[taskId] = Task({
            taskHash: taskHash,
            submitter: msg.sender,
            stakeAmount: msg.value,
            status: TaskStatus.Registered,
            createdAt: block.timestamp,
            resultHash: bytes32(0),
            resultSubmitter: address(0),
            resultSubmittedAt: 0
        });
        
        taskCount++;
        
        emit TaskRegistered(taskId, taskHash, msg.sender, msg.value);
        
        return taskId;
    }
    
    /**
     * @notice Submit a result for a registered task
     * @param taskId The ID of the task
     * @param resultHash Hash of the AI execution result
     */
    function submitResult(uint256 taskId, bytes32 resultHash) 
        external 
        validTaskId(taskId) 
    {
        Task storage task = tasks[taskId];
        require(
            task.status == TaskStatus.Registered,
            "Task not in Registered status"
        );
        require(resultHash != bytes32(0), "Invalid result hash");
        
        task.resultHash = resultHash;
        task.resultSubmitter = msg.sender;
        task.resultSubmittedAt = block.timestamp;  // 记录结果提交时间
        task.status = TaskStatus.Executed;
        
        emit ResultSubmitted(taskId, resultHash, msg.sender);
        emit TaskStatusUpdated(taskId, TaskStatus.Executed);
    }
    
    /**
     * @notice Update task status (called by VACPJudge)
     * @param taskId The ID of the task
     * @param newStatus The new status
     */
    function updateTaskStatus(uint256 taskId, TaskStatus newStatus)
        external
        onlyJudge
        validTaskId(taskId)
    {
        tasks[taskId].status = newStatus;
        emit TaskStatusUpdated(taskId, newStatus);
    }
    
    // ============ 新增调试函数 ============

    function debugGetTask(uint256 taskId)
        external
        view
        validTaskId(taskId)
        returns (
            bytes32 taskHash,
            address submitter,
            uint256 stakeAmount,
            uint8 status,
            uint256 createdAt,
            bytes32 resultHash,
            address resultSubmitter,
            uint256 resultSubmittedAt
        )
    {
        Task storage task = tasks[taskId];
        return (
            task.taskHash,
            task.submitter,
            task.stakeAmount,
            uint8(task.status),
            task.createdAt,
            task.resultHash,
            task.resultSubmitter,
            task.resultSubmittedAt
        );
    }

    /**
     * @notice Transfer task stake to judge contract when challenge is created
     * @param taskId The ID of the task
     */
    function transferStakeToJudge(uint256 taskId)
        external
        onlyJudge
        validTaskId(taskId)
    {
        Task storage task = tasks[taskId];

        // 输出调试信息
        emit DebugTransferStake(
            taskId,
            judgeContract,
            task.stakeAmount,
            uint8(task.status),
            "Start transfer stake"
        );

        // 检查任务状态
        require(
            task.status == TaskStatus.Executed,
            "Task not in Executed status"
        );

        // 检查是否有质押金额
        require(
            task.stakeAmount > 0,
            "Task stake amount is zero"
        );

        // 检查合约余额是否足够
        require(
            address(this).balance >= task.stakeAmount,
            "Registry contract balance insufficient"
        );

        uint256 stakeAmount = task.stakeAmount;
        address targetJudge = judgeContract;

        // 清零金额防止重入
        task.stakeAmount = 0;

        // 再次输出调试信息
        emit DebugTransferStake(
            taskId,
            targetJudge,
            stakeAmount,
            uint8(task.status),
            "Ready to transfer"
        );

        // 使用 transfer 方法转移资金（失败时会自动回滚）
        payable(targetJudge).transfer(stakeAmount);

        // 转账成功后的调试信息
        emit DebugTransferStake(
            taskId,
            targetJudge,
            stakeAmount,
            uint8(task.status),
            "Transfer succeeded"
        );
    }
    
    /**
     * @notice Get task details
     * @param taskId The ID of the task
     * @return task The task struct
     */
    function getTask(uint256 taskId)
        external
        view
        validTaskId(taskId)
        returns (Task memory)
    {
        return tasks[taskId];
    }
    
    /**
     * @notice Set the judge contract address
     * @param _judgeContract Address of VACPJudge contract
     */
    function setJudgeContract(address _judgeContract) external {
        require(judgeContract == address(0), "Judge already set");
        require(_judgeContract != address(0), "Invalid address");
        judgeContract = _judgeContract;
    }
    
    /**
     * @notice Refund stake if challenge period has passed without challenge
     * @param taskId The ID of the task
     */
    function refundStakeIfNoChallenge(uint256 taskId)
        external
        validTaskId(taskId)
    {
        Task storage task = tasks[taskId];
        require(
            task.status == TaskStatus.Executed,
            "Task not in Executed status"
        );
        require(
            task.resultSubmittedAt > 0,
            "Result not submitted"
        );
        require(
            block.timestamp >= task.resultSubmittedAt + CHALLENGE_PERIOD,
            "Challenge period not expired"
        );
        require(
            task.stakeAmount > 0,
            "Stake already refunded"
        );
        
        // 检查是否有未结算的挑战
        // 注意：这里假设如果有挑战，状态应该是 Challenged
        // 如果状态是 Executed 且挑战期已过，说明没有挑战
        
        uint256 refundAmount = task.stakeAmount;
        task.stakeAmount = 0;  // 防止重入攻击
        task.status = TaskStatus.Settled;
        
        // 退回质押金给任务注册者
        payable(task.submitter).transfer(refundAmount);
        
        emit TaskStatusUpdated(taskId, TaskStatus.Settled);
    }
    
    /**
     * @notice Receive ETH
     */
    receive() external payable {
        emit ReceivedETH(msg.sender, msg.value);
    }
    
    fallback() external payable {
        emit ReceivedETH(msg.sender, msg.value);
    }
}