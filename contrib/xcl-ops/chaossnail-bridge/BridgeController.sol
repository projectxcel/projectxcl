// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

/// The existing XCL bridge on ChaosSnail (0xF343...da34). It owns the wXCL token; only its owner can mint.
interface IXclBridge {
    function mintFromXCL(bytes32 xclTxid, address to, uint256 amountWei) external;
    function transferOwnership(address newOwner) external;
    function owner() external view returns (address);
}

/// @title XCL bridge controller
/// @notice Becomes the owner of the existing bridge, so wXCL, balances and liquidity pools stay as they are.
///         Minting goes through here, with limits that hold even if the relayer's hot key leaks:
///           - owner (kept offline): sets roles and limits, unpauses, can hand the bridge to a new controller
///           - minter (the relayer's hot key): can mint within the limits, nothing else
///           - guardian: can only pause
/// @dev    Keeps the bridge's mintFromXCL(bytes32,address,uint256) signature, so the relayer only changes address.
contract BridgeController {
    IXclBridge public immutable bridge;

    address public owner;
    address public pendingOwner;
    address public minter;
    address public guardian;
    bool public paused;

    uint256 public maxPerMint;   // wei of wXCL (18 decimals)
    uint256 public maxPerDay;    // wei of wXCL per UTC day
    uint256 public currentDay;   // block.timestamp / 1 days
    uint256 public mintedToday;  // wei minted in currentDay
    uint256 public totalMinted;  // wei minted through this controller

    event Minted(bytes32 indexed xclTxid, address indexed to, uint256 amountWei);
    event Paused(address indexed by);
    event Unpaused(address indexed by);
    event RolesChanged(address minter, address guardian);
    event LimitsChanged(uint256 maxPerMint, uint256 maxPerDay);
    event OwnershipTransferStarted(address indexed from, address indexed to);
    event OwnershipTransferred(address indexed from, address indexed to);
    event BridgeHandedOver(address indexed newBridgeOwner);

    error NotOwner();
    error NotMinter();
    error NotGuardian();
    error IsPaused();
    error OverMintLimit();
    error OverDailyLimit();
    error ZeroAddress();

    modifier onlyOwner() { if (msg.sender != owner) revert NotOwner(); _; }

    constructor(address bridge_, address owner_, address minter_, address guardian_, uint256 maxPerMint_, uint256 maxPerDay_) {
        if (bridge_ == address(0) || owner_ == address(0) || minter_ == address(0) || guardian_ == address(0)) revert ZeroAddress();
        bridge = IXclBridge(bridge_);
        owner = owner_;
        minter = minter_;
        guardian = guardian_;
        maxPerMint = maxPerMint_;
        maxPerDay = maxPerDay_;
        emit OwnershipTransferred(address(0), owner_);
        emit RolesChanged(minter_, guardian_);
        emit LimitsChanged(maxPerMint_, maxPerDay_);
    }

    /// Same signature as the bridge, so the relayer just points here instead.
    function mintFromXCL(bytes32 xclTxid, address to, uint256 amountWei) external {
        if (msg.sender != minter) revert NotMinter();
        if (paused) revert IsPaused();
        if (amountWei > maxPerMint) revert OverMintLimit();
        uint256 day = block.timestamp / 1 days;
        if (day != currentDay) { currentDay = day; mintedToday = 0; }
        if (mintedToday + amountWei > maxPerDay) revert OverDailyLimit();
        mintedToday += amountWei;
        totalMinted += amountWei;
        bridge.mintFromXCL(xclTxid, to, amountWei); // the bridge still refuses a txid it has already minted
        emit Minted(xclTxid, to, amountWei);
    }

    /// Room left today, for the relayer's queue.
    function remainingToday() external view returns (uint256) {
        if (block.timestamp / 1 days != currentDay) return maxPerDay;
        return mintedToday >= maxPerDay ? 0 : maxPerDay - mintedToday;
    }

    // ---- pause: guardian or owner can stop minting; only the owner can restart it ----
    function pause() external {
        if (msg.sender != guardian && msg.sender != owner) revert NotGuardian();
        paused = true;
        emit Paused(msg.sender);
    }

    function unpause() external onlyOwner {
        paused = false;
        emit Unpaused(msg.sender);
    }

    // ---- owner settings ----
    function setRoles(address minter_, address guardian_) external onlyOwner {
        if (minter_ == address(0) || guardian_ == address(0)) revert ZeroAddress();
        minter = minter_;
        guardian = guardian_;
        emit RolesChanged(minter_, guardian_);
    }

    function setLimits(uint256 maxPerMint_, uint256 maxPerDay_) external onlyOwner {
        maxPerMint = maxPerMint_;
        maxPerDay = maxPerDay_;
        emit LimitsChanged(maxPerMint_, maxPerDay_);
    }

    /// Two-step so a typo can't lock the controller.
    function transferOwnership(address newOwner) external onlyOwner {
        pendingOwner = newOwner;
        emit OwnershipTransferStarted(owner, newOwner);
    }

    function acceptOwnership() external {
        if (msg.sender != pendingOwner) revert NotOwner();
        emit OwnershipTransferred(owner, pendingOwner);
        owner = pendingOwner;
        pendingOwner = address(0);
    }

    /// Escape hatch for future upgrades: hand the bridge to a new controller (or another owner).
    function handOverBridge(address newBridgeOwner) external onlyOwner {
        if (newBridgeOwner == address(0)) revert ZeroAddress();
        bridge.transferOwnership(newBridgeOwner);
        emit BridgeHandedOver(newBridgeOwner);
    }
}
