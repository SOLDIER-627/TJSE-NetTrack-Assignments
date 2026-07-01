// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script, console} from "forge-std/Script.sol";
import {VACPRegistry} from "../VACPRegistry.sol";
import {VACPJudge} from "../VACPJudge.sol";

contract DeployScript is Script {
    function run() external {
        vm.startBroadcast();
        
        // Deploy VACPRegistry
        VACPRegistry registry = new VACPRegistry();
        
        // Deploy VACPJudge
        VACPJudge judge = new VACPJudge(payable(address(registry)));
        
        // Set judge contract in registry
        registry.setJudgeContract(address(judge));
        
        vm.stopBroadcast();
        
        console.log("VACPRegistry deployed at:", address(registry));
        console.log("VACPJudge deployed at:", address(judge));
    }
}