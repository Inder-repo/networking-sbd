import streamlit as st
import json
from datetime import datetime
import plotly.graph_objects as go

# Default configuration
DEFAULT_CONFIG = {
    "questions": {
        "incoming": [
            {"id": "q1", "text": "Is this for internet-facing services?", "useCase": [1, 2]},
            {"id": "q2", "text": "Does it require load balancing?", "useCase": [1, 3]},
            {"id": "q3", "text": "Is SSL/TLS termination required?", "useCase": [1, 2, 3]},
            {"id": "q4", "text": "Is this for VPN access?", "useCase": [4]},
            {"id": "q5", "text": "Does it require WAF protection?", "useCase": [1, 2]},
            {"id": "q6", "text": "Is this for partner/B2B integration?", "useCase": [5]},
            {"id": "q7", "text": "Does it involve API gateway?", "useCase": [6]},
        ],
        "outgoing": [
            {"id": "q1", "text": "Is this for internet access?", "useCase": [1, 2]},
            {"id": "q2", "text": "Does it require proxy services?", "useCase": [1]},
            {"id": "q3", "text": "Is this for cloud service integration?", "useCase": [3, 4]},
            {"id": "q4", "text": "Does it require VPN tunnel?", "useCase": [5]},
            {"id": "q5", "text": "Is this for email services?", "useCase": [6]},
            {"id": "q6", "text": "Does it involve third-party APIs?", "useCase": [7]},
            {"id": "q7", "text": "Is DLP required?", "useCase": [1, 2, 3]},
        ]
    },
    "useCases": {
        "incoming": [
            {"id": 1, "name": "Public Web Application", "components": ["Internet", "Firewall", "WAF", "Load Balancer", "Web Servers"]},
            {"id": 2, "name": "Secure API Endpoint", "components": ["Internet", "API Gateway", "Authentication", "App Servers"]},
            {"id": 3, "name": "Load Balanced Services", "components": ["Internet", "Firewall", "Load Balancer", "App Pool"]},
            {"id": 4, "name": "Remote Access VPN", "components": ["Internet", "VPN Gateway", "Authentication", "Internal Network"]},
            {"id": 5, "name": "B2B Partner Integration", "components": ["Partner Network", "Firewall", "DMZ", "Integration Layer"]},
            {"id": 6, "name": "API Management", "components": ["Internet", "API Gateway", "Rate Limiting", "Microservices"]},
            {"id": 7, "name": "File Transfer Service", "components": ["Internet", "Firewall", "SFTP Gateway", "Storage"]}
        ],
        "outgoing": [
            {"id": 1, "name": "Corporate Internet Access", "components": ["Internal", "Proxy", "Firewall", "Internet"]},
            {"id": 2, "name": "Direct Internet Breakout", "components": ["Internal", "Firewall", "NAT Gateway", "Internet"]},
            {"id": 3, "name": "Cloud Service Integration", "components": ["Internal", "Firewall", "Cloud Gateway", "SaaS"]},
            {"id": 4, "name": "Multi-Cloud Connectivity", "components": ["Internal", "SD-WAN", "Cloud Providers"]},
            {"id": 5, "name": "Site-to-Site VPN", "components": ["Internal", "VPN Gateway", "Encrypted Tunnel", "Remote Site"]},
            {"id": 6, "name": "Email Gateway", "components": ["Internal", "Email Relay", "Security Gateway", "Internet"]},
            {"id": 7, "name": "Third-Party API Access", "components": ["Internal", "API Proxy", "Firewall", "External APIs"]},
            {"id": 8, "name": "CDN Integration", "components": ["Internal", "Firewall", "CDN", "Internet"]},
            {"id": 9, "name": "Backup to Cloud", "components": ["Internal", "Firewall", "Encrypted Channel", "Cloud Storage"]}
        ]
    },
    "controls": {
        "incoming": {
            "1": ["Firewall rules", "WAF policies", "SSL/TLS certificates", "DDoS protection", "IPS/IDS", "Access logs"],
            "2": ["API authentication", "Rate limiting", "OAuth/JWT", "API gateway policies", "Audit logging"],
            "3": ["Load balancer health checks", "Session persistence", "Firewall rules", "SSL offloading"],
            "4": ["VPN authentication", "MFA", "Client certificates", "Access policies", "Session timeout"],
            "5": ["Firewall rules", "Partner IP whitelisting", "Encryption", "DMZ isolation", "Monitoring"],
            "6": ["API keys", "Rate limiting", "Quota management", "API versioning", "Analytics"],
            "7": ["SFTP authentication", "File scanning", "Access controls", "Audit logging", "Encryption"]
        },
        "outgoing": {
            "1": ["Proxy authentication", "URL filtering", "Malware scanning", "SSL inspection", "DLP"],
            "2": ["NAT policies", "Firewall rules", "Egress filtering", "Traffic monitoring"],
            "3": ["Cloud security policies", "Authentication", "Encryption", "API access controls"],
            "4": ["SD-WAN policies", "Routing rules", "QoS", "Encryption", "Monitoring"],
            "5": ["VPN encryption", "Authentication", "Tunnel monitoring", "Failover configuration"],
            "6": ["Email filtering", "DKIM/SPF/DMARC", "Malware scanning", "DLP", "Encryption"],
            "7": ["API authentication", "Rate limiting", "Egress filtering", "Logging"],
            "8": ["CDN configuration", "Cache policies", "SSL/TLS", "Origin protection"],
            "9": ["Encryption", "Access controls", "Backup verification", "Data retention policies"]
        }
    }
}

AVAILABLE_ZONES = [
    "Trusted External Party",
    "Untrusted External Party",
    "External Party",
    "Business Zone",
    "Verified Connectivity Zone",
    "Semi-Trusted Service Zone",
    "Legacy",
    "Demilitarised Zone (DMZ)",
    "Restricted Trusted Host Zone",
    "Remote Access Zone",
    "Access Zone"
]

# Initialize session state
def init_session_state():
    if 'mode' not in st.session_state:
        st.session_state.mode = 'user'
    if 'step' not in st.session_state:
        st.session_state.step = 'flow'
    if 'flow_type' not in st.session_state:
        st.session_state.flow_type = None
    if 'connectivity_type' not in st.session_state:
        st.session_state.connectivity_type = ''
    if 'source_zone' not in st.session_state:
        st.session_state.source_zone = ''
    if 'dest_zone' not in st.session_state:
        st.session_state.dest_zone = ''
    if 'answers' not in st.session_state:
        st.session_state.answers = {}
    if 'ip_addresses' not in st.session_state:
        st.session_state.ip_addresses = {'source': '', 'destination': ''}
    if 'config' not in st.session_state:
        st.session_state.config = DEFAULT_CONFIG
    if 'current_question_idx' not in st.session_state:
        st.session_state.current_question_idx = 0
    if 'admin_tab' not in st.session_state:
        st.session_state.admin_tab = 'questions'

def create_architecture_diagram(components, source_zone, dest_zone, source_ip, dest_ip):
    """Create a flow diagram using Plotly"""
    fig = go.Figure()
    
    # Calculate positions
    n = len(components)
    x_positions = list(range(n))
    y_positions = [0] * n
    
    # Add nodes
    for i, comp in enumerate(components):
        fig.add_trace(go.Scatter(
            x=[i],
            y=[0],
            mode='markers+text',
            marker=dict(size=50, color='lightblue', line=dict(width=2, color='darkblue')),
            text=comp,
            textposition='middle center',
            textfont=dict(size=10),
            hoverinfo='text',
            showlegend=False
        ))
    
    # Add arrows
    for i in range(n - 1):
        fig.add_annotation(
            x=i + 0.5,
            y=0,
            ax=i,
            ay=0,
            xref='x',
            yref='y',
            axref='x',
            ayref='y',
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=2,
            arrowcolor='gray'
        )
    
    fig.update_layout(
        title=f"Network Architecture Diagram<br>Source: {source_zone} → Destination: {dest_zone}",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1, 1]),
        height=300,
        margin=dict(l=20, r=20, t=80, b=20),
        plot_bgcolor='white'
    )
    
    return fig

def determine_use_case():
    """Determine the best matching use case based on answers"""
    questions = st.session_state.config['questions'][st.session_state.flow_type]
    use_case_scores = {}
    
    for q in questions:
        if st.session_state.answers.get(q['id']) == 'yes':
            for uc in q['useCase']:
                use_case_scores[uc] = use_case_scores.get(uc, 0) + 1
    
    if not use_case_scores:
        return 1
    
    max_score = max(use_case_scores.values())
    best_match = next(k for k, v in use_case_scores.items() if v == max_score)
    return best_match

def generate_report():
    """Generate a text report"""
    use_case_id = determine_use_case()
    use_cases = st.session_state.config['useCases'][st.session_state.flow_type]
    use_case = next(uc for uc in use_cases if uc['id'] == use_case_id)
    controls = st.session_state.config['controls'][st.session_state.flow_type][str(use_case_id)]
    
    questions = st.session_state.config['questions'][st.session_state.flow_type]
    
    report = f"""NETWORK ARCHITECTURE DESIGN REPORT
=====================================

Connectivity Type: {st.session_state.connectivity_type}
Flow Type: {st.session_state.flow_type.upper()}
Source Zone: {st.session_state.source_zone}
Destination Zone: {st.session_state.dest_zone}
Source IP(s): {st.session_state.ip_addresses['source'] or 'N/A'}
Destination IP(s): {st.session_state.ip_addresses['destination'] or 'N/A'}

QUESTIONNAIRE RESPONSES
-----------------------
"""
    
    for q in questions:
        report += f"{q['text']}: {st.session_state.answers.get(q['id'], 'N/A')}\n"
    
    report += f"""
RECOMMENDED USE CASE
--------------------
{use_case['name']}

ARCHITECTURE PATTERN
--------------------
{' → '.join(use_case['components'])}

REQUIRED CONTROLS
-----------------
"""
    
    for i, control in enumerate(controls, 1):
        report += f"{i}. {control}\n"
    
    report += f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    return report

def reset_assessment():
    """Reset the assessment to start over"""
    st.session_state.step = 'flow'
    st.session_state.flow_type = None
    st.session_state.connectivity_type = ''
    st.session_state.source_zone = ''
    st.session_state.dest_zone = ''
    st.session_state.answers = {}
    st.session_state.ip_addresses = {'source': '', 'destination': ''}
    st.session_state.current_question_idx = 0

# Main app
def main():
    st.set_page_config(page_title="Network Architecture Designer", layout="wide")
    init_session_state()
    
    # Header
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🌐 Network Architecture Designer")
    with col2:
        if st.session_state.mode == 'user':
            if st.button("⚙️ Admin Mode", use_container_width=True):
                st.session_state.mode = 'admin'
                st.rerun()
        else:
            if st.button("👤 User Mode", use_container_width=True):
                st.session_state.mode = 'user'
                st.rerun()
    
    st.markdown("---")
    
    # USER MODE
    if st.session_state.mode == 'user':
        
        # Step 1: Flow Selection
        if st.session_state.step == 'flow':
            st.header("Select Data Flow Direction")
            st.write("Choose the direction of your network traffic flow")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("➡️ Incoming Data Flow", use_container_width=True, type="primary"):
                    st.session_state.flow_type = 'incoming'
                    st.session_state.step = 'zones'
                    st.rerun()
                st.caption("Traffic coming into your network")
            
            with col2:
                if st.button("⬅️ Outgoing Data Flow", use_container_width=True, type="primary"):
                    st.session_state.flow_type = 'outgoing'
                    st.session_state.step = 'zones'
                    st.rerun()
                st.caption("Traffic leaving your network")
        
        # Step 2: Zones Configuration
        elif st.session_state.step == 'zones':
            st.header("Network Zones Configuration")
            
            with st.form("zones_form"):
                connectivity_type = st.selectbox(
                    "Connectivity Type",
                    ["", "Non-Public Connectivity", "Public Connectivity"],
                    index=["", "Non-Public Connectivity", "Public Connectivity"].index(st.session_state.connectivity_type) if st.session_state.connectivity_type else 0
                )
                
                source_zone = st.selectbox(
                    "Source Zone",
                    [""] + AVAILABLE_ZONES,
                    index=([""] + AVAILABLE_ZONES).index(st.session_state.source_zone) if st.session_state.source_zone else 0
                )
                
                dest_zone = st.selectbox(
                    "Destination Zone",
                    [""] + AVAILABLE_ZONES,
                    index=([""] + AVAILABLE_ZONES).index(st.session_state.dest_zone) if st.session_state.dest_zone else 0
                )
                
                source_ip = st.text_input(
                    "Source IP Address(es)",
                    value=st.session_state.ip_addresses['source'],
                    placeholder="e.g., 192.168.1.0/24"
                )
                
                dest_ip = st.text_input(
                    "Destination IP Address(es)",
                    value=st.session_state.ip_addresses['destination'],
                    placeholder="e.g., 10.0.0.1"
                )
                
                col1, col2 = st.columns(2)
                with col1:
                    back = st.form_submit_button("⬅️ Back", use_container_width=True)
                with col2:
                    submit = st.form_submit_button("Continue to Questions ➡️", use_container_width=True, type="primary")
                
                if back:
                    st.session_state.step = 'flow'
                    st.rerun()
                
                if submit:
                    if connectivity_type and source_zone and dest_zone:
                        st.session_state.connectivity_type = connectivity_type
                        st.session_state.source_zone = source_zone
                        st.session_state.dest_zone = dest_zone
                        st.session_state.ip_addresses = {'source': source_ip, 'destination': dest_ip}
                        st.session_state.step = 'questions'
                        st.session_state.current_question_idx = 0
                        st.rerun()
                    else:
                        st.error("Please fill in all required fields (Connectivity Type, Source Zone, and Destination Zone)")
        
        # Step 3: Questions
        elif st.session_state.step == 'questions':
            questions = st.session_state.config['questions'][st.session_state.flow_type]
            
            if st.session_state.current_question_idx >= len(questions):
                st.session_state.step = 'results'
                st.rerun()
            else:
                current_q = questions[st.session_state.current_question_idx]
                
                # Progress bar
                progress = st.session_state.current_question_idx / len(questions)
                st.progress(progress)
                st.caption(f"Question {st.session_state.current_question_idx + 1} of {len(questions)} - {int(progress * 100)}% Complete")
                
                st.markdown("---")
                st.subheader(f"Question {st.session_state.current_question_idx + 1}")
                st.markdown(f"### {current_q['text']}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("✅ Yes", use_container_width=True, type="primary"):
                        st.session_state.answers[current_q['id']] = 'yes'
                        st.session_state.current_question_idx += 1
                        st.rerun()
                
                with col2:
                    if st.button("❌ No", use_container_width=True):
                        st.session_state.answers[current_q['id']] = 'no'
                        st.session_state.current_question_idx += 1
                        st.rerun()
        
        # Step 4: Results
        elif st.session_state.step == 'results':
            use_case_id = determine_use_case()
            use_cases = st.session_state.config['useCases'][st.session_state.flow_type]
            use_case = next(uc for uc in use_cases if uc['id'] == use_case_id)
            controls = st.session_state.config['controls'][st.session_state.flow_type][str(use_case_id)]
            
            st.success("✅ Assessment Complete!")
            
            # Summary information
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Connectivity Type", st.session_state.connectivity_type)
                st.metric("Flow Type", st.session_state.flow_type.capitalize())
            with col2:
                st.metric("Source Zone", st.session_state.source_zone)
                st.metric("Source IP(s)", st.session_state.ip_addresses['source'] or 'N/A')
            with col3:
                st.metric("Destination Zone", st.session_state.dest_zone)
                st.metric("Destination IP(s)", st.session_state.ip_addresses['destination'] or 'N/A')
            
            st.markdown("---")
            
            # Recommended Use Case
            st.subheader("🎯 Recommended Use Case")
            st.info(f"**{use_case['name']}**")
            
            # Architecture Diagram
            st.subheader("🏗️ Architecture Pattern")
            fig = create_architecture_diagram(
                use_case['components'],
                st.session_state.source_zone,
                st.session_state.dest_zone,
                st.session_state.ip_addresses['source'],
                st.session_state.ip_addresses['destination']
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Required Controls
            st.subheader("🔒 Required Controls")
            for i, control in enumerate(controls, 1):
                st.write(f"{i}. {control}")
            
            # Action buttons
            col1, col2 = st.columns(2)
            with col1:
                report = generate_report()
                st.download_button(
                    "📥 Download Report",
                    report,
                    file_name=f"network-architecture-{st.session_state.flow_type}-{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with col2:
                if st.button("🔄 Start New Assessment", use_container_width=True):
                    reset_assessment()
                    st.rerun()
    
    # ADMIN MODE
    else:
        st.header("⚙️ Administrator Panel")
        
        tab1, tab2, tab3 = st.tabs(["📝 Manage Questions", "🎯 Manage Use Cases", "🔒 Manage Controls"])
        
        with tab1:
            st.subheader("Manage Questions")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Incoming Flow Questions")
                for i, q in enumerate(st.session_state.config['questions']['incoming']):
                    with st.expander(f"Q{i+1}: {q['text'][:50]}..."):
                        st.write(f"**Full text:** {q['text']}")
                        st.write(f"**Use cases:** {', '.join(map(str, q['useCase']))}")
                        if st.button(f"Delete", key=f"del_in_{q['id']}"):
                            st.session_state.config['questions']['incoming'].remove(q)
                            st.rerun()
            
            with col2:
                st.markdown("#### Outgoing Flow Questions")
                for i, q in enumerate(st.session_state.config['questions']['outgoing']):
                    with st.expander(f"Q{i+1}: {q['text'][:50]}..."):
                        st.write(f"**Full text:** {q['text']}")
                        st.write(f"**Use cases:** {', '.join(map(str, q['useCase']))}")
                        if st.button(f"Delete", key=f"del_out_{q['id']}"):
                            st.session_state.config['questions']['outgoing'].remove(q)
                            st.rerun()
        
        with tab2:
            st.subheader("Use Cases")
            st.info("Use case management - view current use cases")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Incoming Use Cases")
                for uc in st.session_state.config['useCases']['incoming']:
                    with st.expander(f"{uc['id']}. {uc['name']}"):
                        st.write("**Components:**")
                        st.write(" → ".join(uc['components']))
            
            with col2:
                st.markdown("#### Outgoing Use Cases")
                for uc in st.session_state.config['useCases']['outgoing']:
                    with st.expander(f"{uc['id']}. {uc['name']}"):
                        st.write("**Components:**")
                        st.write(" → ".join(uc['components']))
        
        with tab3:
            st.subheader("Security Controls")
            st.info("Control management - view current security controls")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Incoming Controls")
                for uc_id, controls in st.session_state.config['controls']['incoming'].items():
                    with st.expander(f"Use Case {uc_id}"):
                        for i, ctrl in enumerate(controls, 1):
                            st.write(f"{i}. {ctrl}")
            
            with col2:
                st.markdown("#### Outgoing Controls")
                for uc_id, controls in st.session_state.config['controls']['outgoing'].items():
                    with st.expander(f"Use Case {uc_id}"):
                        for i, ctrl in enumerate(controls, 1):
                            st.write(f"{i}. {ctrl}")

if __name__ == "__main__":
    main()
