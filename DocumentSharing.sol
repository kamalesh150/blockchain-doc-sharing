// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract DocumentSharing {

    struct Document {
        uint id;
        string cid;
        address owner;
        uint timestamp;
    }

    uint public docCount = 0;

    mapping(uint => Document) public documents;
    mapping(uint => mapping(address => bool)) public accessGranted;

    event DocumentUploaded(uint id, string cid, address owner);
    event AccessGranted(uint id, address user);
    event AccessRevoked(uint id, address user);

    function uploadDocument(string memory _cid) public {
        docCount++;

        documents[docCount] = Document(
            docCount,
            _cid,
            msg.sender,
            block.timestamp
        );

        emit DocumentUploaded(docCount, _cid, msg.sender);
    }

    function grantAccess(uint _docId, address _user) public {
        require(msg.sender == documents[_docId].owner, "Not owner");
        accessGranted[_docId][_user] = true;

        emit AccessGranted(_docId, _user);
    }

    function revokeAccess(uint _docId, address _user) public {
        require(msg.sender == documents[_docId].owner, "Not owner");
        accessGranted[_docId][_user] = false;

        emit AccessRevoked(_docId, _user);
    }

    function checkAccess(uint _docId, address _user) public view returns (bool) {
        if (documents[_docId].owner == _user) {
            return true;
        }
        return accessGranted[_docId][_user];
    }
}
