// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test, console} from "forge-std/Test.sol";
import {VACPRegistry} from "../VACPRegistry.sol";
import {VACPJudge} from "../VACPJudge.sol";

contract VACPTest is Test {
    VACPRegistry public registry;
    VACPJudge public judge;
    
    address public alice = makeAddr("alice");
    address public bob = makeAddr("bob");
    address public charlie = makeAddr("charlie");
    
    function setUp() public {
        registry = new VACPRegistry();
        judge = new VACPJudge(payable(address(registry)));
        registry.setJudgeContract(address(judge));
        
        vm.deal(alice, 10 ether);
        vm.deal(bob, 10 ether);
        vm.deal(charlie, 10 ether);
    }
    
    function testRegisterTask() public {
        bytes32 taskHash = keccak256("test task");
        uint256 stakeAmount = 0.1 ether;
        
        vm.prank(alice);
        uint256 taskId = registry.registerTask{value: stakeAmount}(taskHash);
        
        assertEq(taskId, 0);
        assertEq(registry.taskCount(), 1);
        
        VACPRegistry.Task memory task = registry.getTask(taskId);
        assertEq(task.taskHash, taskHash);
        assertEq(task.submitter, alice);
        assertEq(task.stakeAmount, stakeAmount);
        assertEq(uint8(task.status), uint8(VACPRegistry.TaskStatus.Registered));
    }
    
    function testSubmitResult() public {
        bytes32 taskHash = keccak256("test task");
        bytes32 resultHash = keccak256("result");
        
        vm.prank(alice);
        uint256 taskId = registry.registerTask{value: 0.1 ether}(taskHash);
        
        vm.prank(bob);
        registry.submitResult(taskId, resultHash);
        
        VACPRegistry.Task memory task = registry.getTask(taskId);
        assertEq(task.resultHash, resultHash);
        assertEq(task.resultSubmitter, bob);
        assertEq(uint8(task.status), uint8(VACPRegistry.TaskStatus.Executed));
    }
    
    function testChallengeResult() public {
        bytes32 taskHash = keccak256("test task");
        bytes32 wrongResultHash = keccak256("wrong result");
        bytes32 correctResultHash = keccak256("correct result");
        
        vm.prank(alice);
        uint256 taskId = registry.registerTask{value: 1 ether}(taskHash);
        
        vm.prank(bob);
        registry.submitResult(taskId, wrongResultHash);
        
        // Register jurors
        address juror1 = makeAddr("juror1");
        address juror2 = makeAddr("juror2");
        address juror3 = makeAddr("juror3");
        vm.deal(juror1, 10 ether);
        vm.deal(juror2, 10 ether);
        vm.deal(juror3, 10 ether);
        
        vm.prank(juror1);
        judge.registerAsJuror{value: 0.01 ether}();
        
        vm.prank(juror2);
        judge.registerAsJuror{value: 0.01 ether}();
        
        vm.prank(juror3);
        judge.registerAsJuror{value: 0.01 ether}();
        
        // Check balances before challenge
        uint256 registryBalanceBefore = address(registry).balance;
        uint256 judgeBalanceBefore = address(judge).balance;
        
        // Challenge
        vm.prank(alice);
        uint256 challengeId = judge.challengeResult{value: 0.1 ether}(taskId, correctResultHash);
        
        // Check balances after challenge
        uint256 registryBalanceAfter = address(registry).balance;
        uint256 judgeBalanceAfter = address(judge).balance;
        
        // Registry should have 1 ETH less (task stake transferred to judge)
        assertEq(registryBalanceBefore - registryBalanceAfter, 1 ether);
        
        // Judge should have 1 ETH more (task stake) + 0.1 ETH (challenger stake)
        assertEq(judgeBalanceAfter - judgeBalanceBefore, 1.1 ether);
        
        assertEq(challengeId, 0);
        
        (uint256 cTaskId, address challenger, , , , ) = judge.getChallenge(challengeId);
        assertEq(cTaskId, taskId);
        assertEq(challenger, alice);
        
        // Check task status is now Challenged
        VACPRegistry.Task memory task = registry.getTask(taskId);
        assertEq(uint8(task.status), uint8(VACPRegistry.TaskStatus.Challenged));
        assertEq(task.stakeAmount, 0);
    }
}