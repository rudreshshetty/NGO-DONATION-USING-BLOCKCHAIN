// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * NGO Donation Tracker Smart Contract
 * Records donations on blockchain for transparency
 */

contract DonationTracker {
    
    // Donation structure
    struct Donation {
        address donor;
        string ngoId;
        uint256 amount;
        uint256 timestamp;
        bool verified;
    }
    
    // NGO structure
    struct NGO {
        string name;
        string description;
        address adminAddress;
        bool verified;
        uint256 totalDonations;
    }
    
    // State variables
    mapping(uint256 => Donation) public donations;
    mapping(string => NGO) public ngos;
    mapping(address => uint256[]) public donorDonations;
    
    uint256 public donationCount;
    address public contractOwner;
    
    // Events
    event DonationReceived(
        uint256 indexed donationId,
        address indexed donor,
        string ngoId,
        uint256 amount
    );
    
    event NGORegistered(
        string indexed ngoId,
        string name,
        address adminAddress
    );
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this function");
        _;
    }
    
    // Constructor
    constructor() {
        contractOwner = msg.sender;
        donationCount = 0;
    }
    
    // Register an NGO
    function registerNGO(
        string memory _ngoId,
        string memory _name,
        string memory _description,
        address _adminAddress
    ) public onlyOwner {
        ngos[_ngoId] = NGO(_name, _description, _adminAddress, false, 0);
        emit NGORegistered(_ngoId, _name, _adminAddress);
    }
    
    // Verify an NGO
    function verifyNGO(string memory _ngoId) public onlyOwner {
        ngos[_ngoId].verified = true;
    }
    
    // Make a donation
    function makeDonation(string memory _ngoId) public payable {
        require(msg.value > 0, "Donation amount must be greater than 0");
        require(bytes(ngos[_ngoId].name).length > 0, "NGO does not exist");
        
        uint256 donationId = donationCount++;
        
        donations[donationId] = Donation(
            msg.sender,
            _ngoId,
            msg.value,
            block.timestamp,
            true
        );
        
        donorDonations[msg.sender].push(donationId);
        ngos[_ngoId].totalDonations += msg.value;
        
        emit DonationReceived(donationId, msg.sender, _ngoId, msg.value);
    }
    
    // Get donor donation history
    function getDonorDonations(address _donor) public view returns (uint256[] memory) {
        return donorDonations[_donor];
    }
    
    // Get NGO total donations
    function getNGOTotalDonations(string memory _ngoId) public view returns (uint256) {
        return ngos[_ngoId].totalDonations;
    }
    
    // Withdraw funds (only owner)
    function withdrawFunds(uint256 _amount) public onlyOwner {
        require(_amount <= address(this).balance, "Insufficient balance");
        payable(contractOwner).transfer(_amount);
    }
    
    // Get contract balance
    function getBalance() public view returns (uint256) {
        return address(this).balance;
    }
}
