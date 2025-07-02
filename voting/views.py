# views.py

from django.shortcuts import render, get_object_or_404
from django.utils.timezone import now
from elections.models import Election, candidate
from .models import vote
from solcx import compile_source, install_solc
from elections.models import candidate
import os
from rest_framework.permissions import IsAuthenticated, AllowAny
from evoting.settings import BASE_DIR
from web3 import Web3
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .serializers import VoteSerializer
from elections.serializers import ElectionSerializer, candidateSerializer
from rest_framework import generics
from rest_framework.response import Response
from django.http import JsonResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework import permissions
import json
from elections.models import Election
from .models import vote
from rest_framework.views import APIView

# List upcoming elections
class VotingView(generics.ListCreateAPIView):
    serializer_class = ElectionSerializer
    queryset = Election.objects.filter(start_time__gte=now())


# List all candidates
class CandidateView(generics.ListCreateAPIView):
    queryset = candidate.objects.all()
    serializer_class = candidateSerializer


# List or create votes
class VoteView(generics.ListCreateAPIView):
    queryset = vote.objects.all()
    serializer_class = VoteSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=201)


class CastVoteAPIView(APIView):
    permission_classes = [AllowAny]  # or IsAuthenticated if you want auth

    def post(self, request, election_id):
        user = request.user
        candidate_id = request.data.get('candidate_id')

        if not candidate_id:
            return Response({'error': 'candidate_id is required'}, status=400)

        election = get_object_or_404(Election, id=election_id)
        if not election.contract_address:
            return Response({'error': 'Election contract not deployed'}, status=400)

        # Map candidate_id to index
        candidates_qs = candidate.objects.filter(election=election).order_by('created_at')
        candidate_index = None
        for idx, c in enumerate(candidates_qs):
            if c.id == int(candidate_id):
                candidate_index = idx
                break
        if candidate_index is None:
            return Response({'error': 'Candidate not found in this election'}, status=404)

        if not user.wallet_address:
            return Response({'error': 'User wallet address missing'}, status=400)

        # Path to ABI
        abi_path = os.path.join(BASE_DIR, 'voting_contracts', 'VotingABI.json')
        if not os.path.exists(abi_path):
            return Response({'error': 'VotingABI.json file not found. Deploy contract first.'}, status=500)

        with open(abi_path) as f:
            abi = json.load(f)

        # Connect to blockchain
        web3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))

        contract = web3.eth.contract(address=election.contract_address, abi=abi)

        try:
            tx_hash = contract.functions.vote(candidate_index).transact({'from': user.wallet_address})
            receipt = web3.eth.wait_for_transaction_receipt(tx_hash)
        except Exception as e:
            return Response({'error': f'Blockchain transaction failed: {str(e)}'}, status=500)

        # Save vote record
        vote.objects.create(user=user, election=election)

        return Response({'status': 'Vote recorded on blockchain', 'tx_hash': tx_hash.hex()})


# Deploy contract view
class DeployElectionContractAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, election_id):
        election = get_object_or_404(Election, id=election_id)

        if election.contract_address:
            return Response({"message": "Contract already deployed", "contract_address": election.contract_address})

        candidates_qs = candidate.objects.filter(election=election).order_by('created_at')
        if not candidates_qs.exists():
            return Response({"error": "No candidates for this election"}, status=400)

        candidate_names = [c.name for c in candidates_qs]

        contract_path = os.path.join(BASE_DIR, 'contracts', 'Voting.sol')
        if not os.path.exists(contract_path):
            return Response({"error": f"Contract source file not found at {contract_path}"}, status=500)

        # Read Solidity source
        with open(contract_path, "r") as f:
            source_code = f.read()

        # Install solc compiler if needed
        install_solc("0.8.0")

        compiled_sol = compile_source(source_code, solc_version="0.8.0")
        _, contract_interface = compiled_sol.popitem()

        # Connect to Ganache
        web3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
        web3.eth.default_account = web3.eth.accounts[0]

        # Deploy contract with candidate names
        Voting = web3.eth.contract(abi=contract_interface["abi"], bytecode=contract_interface["bin"])
        tx_hash = Voting.constructor(candidate_names).transact()
        tx_receipt = web3.eth.wait_for_transaction_receipt(tx_hash)

        # Ensure ABI directory exists
        abi_dir = os.path.join(BASE_DIR, 'voting_contracts')
        os.makedirs(abi_dir, exist_ok=True)
        abi_path = os.path.join(abi_dir, 'VotingABI.json')

        # Save ABI to file
        with open(abi_path, "w") as f:
            json.dump(contract_interface["abi"], f)

        # Save contract address
        election.contract_address = tx_receipt.contractAddress
        election.save()

        return Response({
            "message": "Contract deployed successfully",
            "contract_address": tx_receipt.contractAddress
        })
