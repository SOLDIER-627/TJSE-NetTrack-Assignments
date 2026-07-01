// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./VACPRegistry.sol";

/**
 * @title VACPJudge
 * @notice Core challenge and settlement mechanism for VACP
 * @dev Manages challenges, juror selection, and reward/penalty distribution
 */
contract VACPJudge {
    // ============ Structs ============
    
    struct Challenge {
        uint256 taskId;
        address challenger;
        address resultSubmitter;
        bytes32 claimedResultHash;
        ChallengeStatus status;
        uint256 createdAt;
        uint256 settledAt;
        uint256 jurorCount;
        uint256 challengerStake;  // 挑战者质押金额
        uint256 taskStake;        // 任务质押金额（在挑战创建时从Registry获取）
        mapping(address => bool) jurors;
        mapping(address => bytes32) jurorVotes;
        uint256 votesForChallenger;
        uint256 votesForSubmitter;
    }
    
    enum ChallengeStatus {
        Pending,
        Voting,
        Settled
    }
    
    // ============ State Variables ============
    
    VACPRegistry public registry;
    mapping(uint256 => Challenge) public challenges;
    uint256 public challengeCount;
    
    uint256 public constant JUROR_COUNT = 3;
    uint256 public constant JUROR_STAKE = 0.01 ether;
    // 挑战押金：D_c = 0.1 × 信誉系数 R (R ∈ [0.5, 1.5])
    uint256 public constant MIN_CHALLENGER_STAKE = 0.05 ether;  // 0.1 × 0.5
    uint256 public constant MAX_CHALLENGER_STAKE = 0.15 ether;  // 0.1 × 1.5
    uint256 public constant JURY_REWARD_TOTAL = 0.03 ether;  // 每次挑战陪审团可分得总额
    
    address[] public jurorPool;
    mapping(address => bool) public isJuror;
    
    // ============ Events ============
    
    event ChallengeCreated(
        uint256 indexed challengeId,
        uint256 indexed taskId,
        address indexed challenger,
        address resultSubmitter
    );
    
    event JurorsSelected(
        uint256 indexed challengeId,
        address[] jurors
    );
    
    event JurorVoted(
        uint256 indexed challengeId,
        address indexed juror,
        bytes32 voteHash
    );
    
    event AllJurorsVoted(
        uint256 indexed challengeId
    );
    
    event ChallengeSettled(
        uint256 indexed challengeId,
        bool challengerWon,
        uint256 penaltyAmount,
        uint256 rewardAmount
    );
    
    event ReceivedETH(
        address from,
        uint256 amount
    );
    
    // ============ Constructor ============
    
    constructor(address payable _registry) {
        require(_registry != address(0), "Invalid registry address");
        registry = VACPRegistry(_registry);
    }
    
    // ============ Receive ETH ============
    
    /**
     * @notice Receive ETH transfers
     */
    receive() external payable {
        emit ReceivedETH(msg.sender, msg.value);
    }
    
    fallback() external payable {
        emit ReceivedETH(msg.sender, msg.value);
    }
    
    // ============ Functions ============
    
    /**
     * @notice Register as a potential juror
     */
    function registerAsJuror() external payable {
        require(msg.value >= JUROR_STAKE, "Insufficient stake");
        require(!isJuror[msg.sender], "Already registered");
        
        jurorPool.push(msg.sender);
        isJuror[msg.sender] = true;
    }
    
    /**
     * @notice Challenge a submitted result with dynamic stake amount
     * @param taskId The ID of the task
     * @param claimedResultHash The result hash claimed by challenger
     * @return challengeId The ID of the created challenge
     * @dev Challenger must send ETH with the transaction as stake amount
     *      Stake amount must be between MIN_CHALLENGER_STAKE and MAX_CHALLENGER_STAKE
     */
    function challengeResult(uint256 taskId, bytes32 claimedResultHash)
        external
        payable
        returns (uint256)
    {
        require(msg.value >= MIN_CHALLENGER_STAKE && msg.value <= MAX_CHALLENGER_STAKE, "Challenger stake out of valid range");
        
        VACPRegistry.Task memory task = registry.getTask(taskId);
        require(
            task.status == VACPRegistry.TaskStatus.Executed,
            "Task not in Executed status"
        );
        require(
            claimedResultHash != task.resultHash,
            "Result hash matches submitted result"
        );
        require(claimedResultHash != bytes32(0), "Invalid result hash");
        
        // 关键修改：先保存原始质押金额，再转移
        uint256 originalTaskStake = task.stakeAmount; // 保存原始值
        registry.transferStakeToJudge(taskId);

        uint256 challengeId = challengeCount;
        Challenge storage challenge = challenges[challengeId];
        
        challenge.taskId = taskId;
        challenge.challenger = msg.sender;
        challenge.resultSubmitter = task.resultSubmitter;
        challenge.claimedResultHash = claimedResultHash;
        challenge.challengerStake = msg.value;
        challenge.taskStake = originalTaskStake; // 保存原始质押金额，不是转移后的
        challenge.status = ChallengeStatus.Pending;
        challenge.createdAt = block.timestamp;
        
        challengeCount++;
        
        emit ChallengeCreated(
            challengeId,
            taskId,
            msg.sender,
            task.resultSubmitter
        );
        
        _selectJurors(challengeId);
        
        return challengeId;
    }
    
    /**
     * @notice Select random jurors for a challenge
     * @param challengeId The ID of the challenge
     */
    function _selectJurors(uint256 challengeId) internal {
        Challenge storage challenge = challenges[challengeId];
        address challenger = challenge.challenger;
        address resultSubmitter = challenge.resultSubmitter;
        
        // 计算可用的陪审团数量（排除挑战者和提交者）
        uint256 availableJurors = 0;
        for (uint256 i = 0; i < jurorPool.length; i++) {
            if (jurorPool[i] != challenger && jurorPool[i] != resultSubmitter) {
                availableJurors++;
            }
        }
        
        require(availableJurors >= JUROR_COUNT, "Not enough jurors (excluding challenger and submitter)");
        
        address[] memory selectedJurors = new address[](JUROR_COUNT);
        
        // Pseudo-random selection based on block data
        // In production, use Chainlink VRF for true randomness
        uint256 seed = uint256(
            keccak256(
                abi.encodePacked(
                    block.timestamp,
                    block.prevrandao,
                    challengeId
                )
            )
        );
        
        for (uint256 i = 0; i < JUROR_COUNT; i++) {
            uint256 attempts = 0;
            address juror;
            
            // 随机选择，但排除挑战者、提交者和已选择的陪审团
            while (attempts < jurorPool.length * 2) {
                uint256 index = (seed + i + attempts) % jurorPool.length;
                juror = jurorPool[index];
                
                // 排除挑战者
                if (juror == challenger) {
                    attempts++;
                    continue;
                }
                
                // 排除提交者
                if (juror == resultSubmitter) {
                    attempts++;
                    continue;
                }
                
                // 排除已选择的陪审团
                if (challenge.jurors[juror]) {
                    attempts++;
                    continue;
                }
                
                // 找到合适的陪审团
                break;
            }
            
            require(juror != challenger, "Cannot select challenger as juror");
            require(juror != resultSubmitter, "Cannot select result submitter as juror");
            require(!challenge.jurors[juror], "Cannot select duplicate juror");
            require(juror != address(0), "Invalid juror address");
            
            challenge.jurors[juror] = true;
            selectedJurors[i] = juror;
        }
        
        challenge.jurorCount = JUROR_COUNT;
        challenge.status = ChallengeStatus.Voting;
        
        emit JurorsSelected(challengeId, selectedJurors);
    }
    
    /**
     * @notice Submit vote as a juror
     * @param challengeId The ID of the challenge
     * @param voteHash Hash of the verification result
     */
    function submitJurorVote(uint256 challengeId, bytes32 voteHash)
        external
    {
        require(challengeId < challengeCount, "Invalid challenge ID");
        Challenge storage challenge = challenges[challengeId];
        require(
            challenge.status == ChallengeStatus.Voting,
            "Challenge not in Voting status"
        );
        require(challenge.jurors[msg.sender], "Not a selected juror");
        require(
            challenge.jurorVotes[msg.sender] == bytes32(0),
            "Already voted"
        );
        
        challenge.jurorVotes[msg.sender] = voteHash;
        
        // Non-zero hash = challenger wins, zero hash = submitter wins
        if (voteHash != bytes32(0)) {
            challenge.votesForChallenger++;
        } else {
            challenge.votesForSubmitter++;
        }
        
        emit JurorVoted(challengeId, msg.sender, voteHash);
        
        // Check if all jurors have voted
        // 注意：不在这里自动结算，避免transfer失败导致投票被revert
        // 结算可以通过外部调用 settleChallenge 函数来完成
        if (
            challenge.votesForChallenger + challenge.votesForSubmitter ==
            challenge.jurorCount
        ) {
            // 发出事件，让外部知道可以结算了
            emit AllJurorsVoted(challengeId);
            // 不在这里调用 _settleChallenge，避免transfer失败导致投票被revert
        }
    }
    
    /**
     * @notice Settle a challenge based on juror votes
     * @param challengeId The ID of the challenge
     */
    function _settleChallenge(uint256 challengeId) internal {
        Challenge storage challenge = challenges[challengeId];
        require(
            challenge.status == ChallengeStatus.Voting,
            "Challenge not in Voting status"
        );
        
        // 确定投票结果
        bool challengerWon = challenge.votesForChallenger > challenge.votesForSubmitter;
        bool unanimous3to0 = challenge.votesForChallenger == 3 || challenge.votesForSubmitter == 3;
        
        // 步骤1: 处理挑战者押金
        if (challengerWon) {
            // 挑战成功: 返还押金 + 50%任务押金奖励
            payable(challenge.challenger).transfer(
                challenge.challengerStake + (challenge.taskStake * 50) / 100
            );
        } else {
            // 挑战失败: 根据投票比例返还押金
            uint256 refundRatio = (challenge.votesForChallenger == 1 && challenge.votesForSubmitter == 2) ? 60 :
                               (challenge.votesForChallenger == 0 && challenge.votesForSubmitter == 3) ? 20 : 50;
            payable(challenge.challenger).transfer((challenge.challengerStake * refundRatio) / 100);
        }
        
        // 步骤2: 处理陪审团奖励（固定3人：多数2人，少数1人）
        // 分配陪审团奖励
        bool challengerIsMajority = challenge.votesForChallenger > challenge.votesForSubmitter;
        for (uint256 i = 0; i < jurorPool.length; i++) {
            address juror = jurorPool[i];
            if (challenge.jurors[juror]) {
                bool votedForChallenger = challenge.jurorVotes[juror] != bytes32(0);
                bool isMajority = (votedForChallenger && challengerIsMajority) || 
                                (!votedForChallenger && !challengerIsMajority);
                
                // 直接计算奖励：3:0结果平均分配，2:1结果多数120%少数80%
                uint256 reward = unanimous3to0 ? JURY_REWARD_TOTAL / 3 :
                                 isMajority ? (JURY_REWARD_TOTAL * 120) / 300 :
                                            (JURY_REWARD_TOTAL * 80) / 300;
                
                payable(juror).transfer(reward);
            }
        }
        
        // 步骤3: 更新挑战状态
        challenge.status = ChallengeStatus.Settled;
        challenge.settledAt = block.timestamp;
        
        registry.updateTaskStatus(
            challenge.taskId,
            VACPRegistry.TaskStatus.Settled
        );
        
        emit ChallengeSettled(
            challengeId,
            challengerWon,
            challenge.taskStake,
            challengerWon ? (challenge.taskStake * 50) / 100 : 0
        );
    }
    
    // 辅助函数: 计算最大值
    function max(uint256 a, uint256 b) internal pure returns (uint256) {
        return a > b ? a : b;
    }
    
    // 辅助函数: 计算最小值
    function min(uint256 a, uint256 b) internal pure returns (uint256) {
        return a < b ? a : b;
    }
    
    /**
     * @notice Settle a challenge manually (called after all jurors have voted)
     * @param challengeId The ID of the challenge
     */
    function settleChallenge(uint256 challengeId) external {
        Challenge storage challenge = challenges[challengeId];
        require(
            challenge.status == ChallengeStatus.Voting,
            "Challenge not in Voting status"
        );
        require(
            challenge.votesForChallenger + challenge.votesForSubmitter == challenge.jurorCount,
            "Not all jurors have voted"
        );
        _settleChallenge(challengeId);
    }
    
    /**
     * @notice Get challenge details
     */
    function getChallenge(uint256 challengeId)
        external
        view
        returns (
            uint256 taskId,
            address challenger,
            address resultSubmitter,
            ChallengeStatus status,
            uint256 votesForChallenger,
            uint256 votesForSubmitter
        )
    {
        require(challengeId < challengeCount, "Invalid challenge ID");
        Challenge storage challenge = challenges[challengeId];
        return (
            challenge.taskId,
            challenge.challenger,
            challenge.resultSubmitter,
            challenge.status,
            challenge.votesForChallenger,
            challenge.votesForSubmitter
        );
    }
    
    /**
     * @notice Get detailed challenge information
     */
    function getChallengeDetailed(uint256 challengeId)
        external
        view
        returns (
            uint256 taskId,
            address challenger,
            address resultSubmitter,
            ChallengeStatus status,
            uint256 votesForChallenger,
            uint256 votesForSubmitter,
            uint256 challengerStake,
            uint256 taskStake  // 新增字段
        )
    {
        require(challengeId < challengeCount, "Invalid challenge ID");
        Challenge storage challenge = challenges[challengeId];
        return (
            challenge.taskId,
            challenge.challenger,
            challenge.resultSubmitter,
            challenge.status,
            challenge.votesForChallenger,
            challenge.votesForSubmitter,
            challenge.challengerStake,
            challenge.taskStake  // 新增
        );
    }
    
    /**
     * @notice Get jurors for a challenge
     */
    function getChallengeJurors(uint256 challengeId)
        external
        view
        returns (address[] memory)
    {
        require(challengeId < challengeCount, "Invalid challenge ID");
        Challenge storage challenge = challenges[challengeId];
        address[] memory jurors = new address[](challenge.jurorCount);
        uint256 index = 0;
        
        for (uint256 i = 0; i < jurorPool.length && index < challenge.jurorCount; i++) {
            if (challenge.jurors[jurorPool[i]]) {
                jurors[index] = jurorPool[i];
                index++;
            }
        }
        
        return jurors;
    }
}