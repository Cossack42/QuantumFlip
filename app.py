"""
QuantumRandom Flask Backend
A hilariously over-engineered coin flipper using IBM Quantum computers.
"""

import os
import time
import random
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string, Response
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler, Session
import json
import traceback
from queue import Queue
import threading

app = Flask(__name__)

# Global log queue for streaming to frontend
log_queue = Queue()

def log_to_frontend(message):
    """Send log message to both console and frontend"""
    print(message)  # Still print to console
    log_queue.put(message)  # Also send to frontend

class QuantumCreditManager:
    """Tracks quantum credit usage with safety limits"""
    
    def __init__(self):
        self.credits_used = 0.0
        self.demo_mode = os.getenv('DEMO_MODE', 'true').lower() == 'true'
        self.safety_limit = 1.0 if self.demo_mode else 10.0  # Credit limits
        
    def estimate_cost(self, shots, execution_time=None):
        """Estimate cost of quantum operation"""
        base_cost_per_shot = 0.0002  # Rough estimate
        return shots * base_cost_per_shot
        
    def can_afford(self, estimated_cost):
        """Check if we can afford this operation"""
        return (self.credits_used + estimated_cost) < self.safety_limit
        
    def record_usage(self, cost):
        """Record actual usage"""
        self.credits_used += cost
        
    def get_status(self):
        """Get current credit status"""
        return {
            'credits_used': round(self.credits_used, 4),
            'estimated_cost_usd': round(self.credits_used * 0.016, 3),  # Rough USD conversion
            'demo_mode': self.demo_mode,
            'safety_limit': self.safety_limit
        }

class QuantumCoinFlipper:
    """The absurdly over-engineered quantum coin flipper"""
    
    def __init__(self):
        self.service = None
        self.backend = None
        self.credit_manager = QuantumCreditManager()
        self.demo_mode = os.getenv('DEMO_MODE', 'true').lower() == 'true'
        self.last_backend_check = 0
        self.backend_cache_duration = 300  # 5 minutes
        
    def initialize_quantum_service(self):
        """Initialize IBM Quantum service with error handling"""
        try:
            token = os.getenv('IBM_QUANTUM_TOKEN')
            if not token:
                return False, "No IBM Quantum token found"
                
            self.service = QiskitRuntimeService(
                channel="ibm_quantum_platform",
                token=token
            )
            
            # Get an available backend
            success, message = self._select_backend()
            return success, message
            
        except Exception as e:
            return False, f"Failed to initialize quantum service: {str(e)}"
    
    def _select_backend(self):
        """Select the best available quantum backend"""
        try:
            # Check cache
            if time.time() - self.last_backend_check < self.backend_cache_duration and self.backend:
                return True, f"Using cached backend: {self.backend.name}"
            
            # Get operational backends (real hardware only)
            backends = self.service.backends(
                filters=lambda x: x.configuration().n_qubits >= 1 and 
                                 not x.configuration().simulator and
                                 x.status().operational
            )
            
            if not backends:
                return False, "No operational quantum backends available"
            
            # Select least busy backend
            backend_info = []
            for backend in backends:
                try:
                    status = backend.status()
                    backend_info.append({
                        'backend': backend,
                        'pending_jobs': status.pending_jobs,
                        'name': backend.name
                    })
                except:
                    continue
            
            if not backend_info:
                return False, "Could not get status for any backends"
            
            # Sort by pending jobs (least busy first)
            backend_info.sort(key=lambda x: x['pending_jobs'])
            self.backend = backend_info[0]['backend']
            self.last_backend_check = time.time()
            
            return True, f"Selected backend: {self.backend.name} ({backend_info[0]['pending_jobs']} pending jobs)"
            
        except Exception as e:
            return False, f"Backend selection failed: {str(e)}"
    
    def create_coin_flip_circuit(self):
        """Create the quantum coin flip circuit"""
        qc = QuantumCircuit(1, 1)
        qc.h(0)  # Hadamard gate for superposition
        qc.measure(0, 0)  # Measure the qubit
        return qc
    
    def flip_quantum_coin(self):
        """Perform the absurdly expensive quantum coin flip"""
        start_time = time.time()
        
        # Determine shots based on mode
        shots = 10 if self.demo_mode else 1000
        log_to_frontend(f"\n⚡ [QUANTUM] Starting flip with {shots} shots (demo_mode: {self.demo_mode})")
        
        try:
            # Initialize service if needed
            if not self.service:
                log_to_frontend("🔌 [QUANTUM] Initializing IBM Quantum service...")
                success, message = self.initialize_quantum_service()
                if not success:
                    log_to_frontend(f"❌ [QUANTUM] Service initialization failed: {message}")
                    return self._fallback_to_classical(f"Quantum service unavailable: {message}")
                log_to_frontend(f"✅ [QUANTUM] Service initialized: {message}")
            
            # Check credits
            estimated_cost = self.credit_manager.estimate_cost(shots)
            log_to_frontend(f"💰 [QUANTUM] Estimated cost: {estimated_cost:.4f} credits")
            if not self.credit_manager.can_afford(estimated_cost):
                log_to_frontend("🚨 [QUANTUM] Insufficient credits! Falling back to classical...")
                return self._fallback_to_classical("Insufficient quantum credits")
            
            # Create and optimize circuit
            log_to_frontend("🔬 [QUANTUM] Creating quantum circuit...")
            circuit = self.create_coin_flip_circuit()
            log_to_frontend(f"🎯 [QUANTUM] Transpiling for backend: {self.backend.name}")
            transpiled_circuit = transpile(circuit, backend=self.backend, optimization_level=3)
            
            # Execute on quantum hardware
            log_to_frontend(f"🚀 [QUANTUM] Executing on {self.backend.name} with {shots} shots...")
            with Session(service=self.service, backend=self.backend) as session:
                sampler = Sampler(session=session)
                log_to_frontend("⏳ [QUANTUM] Job submitted to quantum computer...")
                job = sampler.run(transpiled_circuit, shots=shots)
                log_to_frontend("⏱️ [QUANTUM] Waiting for quantum measurement results...")
                result = job.result()
                log_to_frontend("🎊 [QUANTUM] Quantum measurement complete!")
            
            # Process results
            execution_time = time.time() - start_time
            quasi_dist = result.quasi_dists[0]
            
            # Convert to coin flip result
            if 0 in quasi_dist and quasi_dist[0] > 0.5:
                coin_result = "heads"
            else:
                coin_result = "tails"
            log_to_frontend(f"🪙 [QUANTUM] Result: {coin_result.upper()} (probability distribution: {dict(quasi_dist)})")
            
            # Record actual usage
            actual_cost = self.credit_manager.estimate_cost(shots, execution_time)
            self.credit_manager.record_usage(actual_cost)
            
            return {
                'result': coin_result,
                'quantum': True,
                'backend': self.backend.name,
                'shots': shots,
                'credits_used': round(actual_cost, 4),
                'execution_time': round(execution_time, 1),
                'quasi_distribution': dict(quasi_dist),
                'demo_mode': self.demo_mode
            }
            
        except Exception as e:
            log_to_frontend(f"❌ [QUANTUM] Quantum flip failed: {str(e)}")
            log_to_frontend("📋 [QUANTUM] Full error traceback:")
            traceback.print_exc()
            return self._fallback_to_classical(f"Quantum error: {str(e)}")
    
    def _fallback_to_classical(self, reason):
        """Fallback to classical random when quantum fails"""
        log_to_frontend(f"🔄 [CLASSICAL] Falling back to classical randomness: {reason}")
        execution_time = random.uniform(0.1, 0.3)  # Fake some delay
        classical_result = random.choice(['heads', 'tails'])
        log_to_frontend(f"🎲 [CLASSICAL] Classical result: {classical_result.upper()}")
        return {
            'result': classical_result,
            'quantum': False,
            'backend': 'classical_fallback',
            'shots': 1,
            'credits_used': 0.0,
            'execution_time': execution_time,
            'fallback_reason': reason,
            'demo_mode': self.demo_mode
        }
    
    def get_quantum_status(self):
        """Get current quantum system status"""
        try:
            if not self.service:
                success, message = self.initialize_quantum_service()
                if not success:
                    return {
                        'quantum_available': False,
                        'backend': None,
                        'demo_mode': self.demo_mode,
                        'backend_status': False,
                        'pending_jobs': 0,
                        'error': message
                    }
            
            if self.backend:
                try:
                    status = self.backend.status()
                    return {
                        'quantum_available': True,
                        'backend': self.backend.name,
                        'demo_mode': self.demo_mode,
                        'backend_status': status.operational,
                        'pending_jobs': status.pending_jobs
                    }
                except:
                    pass
            
            return {
                'quantum_available': False,
                'backend': None,
                'demo_mode': self.demo_mode,
                'backend_status': False,
                'pending_jobs': 0,
                'error': 'Backend status unavailable'
            }
            
        except Exception as e:
            return {
                'quantum_available': False,
                'backend': None,
                'demo_mode': self.demo_mode,
                'backend_status': False,
                'pending_jobs': 0,
                'error': str(e)
            }

# Global quantum flipper instance
quantum_flipper = QuantumCoinFlipper()

@app.route('/')
def index():
    """Serve the frontend"""
    try:
        with open('index.html', 'r') as f:
            return f.read()
    except FileNotFoundError:
        return """
        <h1>Quantum Coin Flipper Backend</h1>
        <p>Frontend not found. Please save the provided HTML as 'index.html' in the same directory.</p>
        <p>API Endpoints:</p>
        <ul>
            <li>POST /flip - Flip the quantum coin</li>
            <li>GET /status - Check quantum system status</li>
            <li>GET /credits - Check credit usage</li>
        </ul>
        """

@app.route('/flip', methods=['POST'])
def flip_coin():
    """Flip the quantum coin"""
    log_to_frontend("\n🎲 [API] Quantum coin flip requested!")
    try:
        result = quantum_flipper.flip_quantum_coin()
        log_to_frontend(f"✅ [API] Flip completed: {result['result']} (quantum: {result['quantum']})")
        return jsonify(result)
    except Exception as e:
        print(f"Flip endpoint error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'result': random.choice(['heads', 'tails']),
            'quantum': False,
            'backend': 'error_fallback',
            'shots': 1,
            'credits_used': 0.0,
            'execution_time': 0.1,
            'error': str(e),
            'demo_mode': quantum_flipper.demo_mode
        })

@app.route('/status', methods=['GET'])
def get_status():
    """Get quantum system status"""
    log_to_frontend("🔍 [API] Status check requested")
    try:
        status = quantum_flipper.get_quantum_status()
        log_to_frontend(f"📊 [API] Status: quantum_available={status.get('quantum_available', False)}")
        return jsonify(status)
    except Exception as e:
        return jsonify({
            'quantum_available': False,
            'backend': None,
            'demo_mode': quantum_flipper.demo_mode,
            'backend_status': False,
            'pending_jobs': 0,
            'error': str(e)
        })

@app.route('/credits', methods=['GET'])
def get_credits():
    """Get current credit usage"""
    log_to_frontend("💳 [API] Credit usage check requested")
    try:
        credits = quantum_flipper.credit_manager.get_status()
        log_to_frontend(f"💰 [API] Credits used: {credits.get('credits_used', 0)} (${credits.get('estimated_cost_usd', 0)})")
        return jsonify(credits)
    except Exception as e:
        return jsonify({
            'credits_used': 0.0,
            'estimated_cost_usd': 0.0,
            'demo_mode': quantum_flipper.demo_mode,
            'error': str(e)
        })

@app.route('/logs', methods=['GET'])
def stream_logs():
    """Stream log messages to frontend via Server-Sent Events"""
    def generate():
        while True:
            try:
                # Get log message from queue (blocks until available)
                message = log_queue.get(timeout=30)
                yield f"data: {json.dumps({'message': message, 'timestamp': datetime.now().isoformat()})}\n\n"
            except:
                # Send heartbeat if no messages
                yield f"data: {json.dumps({'heartbeat': True, 'timestamp': datetime.now().isoformat()})}\n\n"
    
    return Response(generate(), mimetype='text/event-stream',
                   headers={'Cache-Control': 'no-cache',
                          'Connection': 'keep-alive',
                          'Access-Control-Allow-Origin': '*'})

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'demo_mode': quantum_flipper.demo_mode
    })

if __name__ == '__main__':
    print("🪙 Quantum Coin Flipper Starting...")
    print(f"Demo Mode: {os.getenv('DEMO_MODE', 'true')}")
    print(f"IBM Token: {'Set' if os.getenv('IBM_QUANTUM_TOKEN') else 'Not Set'}")
    print("Visit http://localhost:5000 to flip quantum coins!")
    
    app.run(debug=True, host='0.0.0.0', port=5002)