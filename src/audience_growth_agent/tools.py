"""Tool definitions for the Audience Growth Agent."""

from anthropic import beta_tool


@beta_tool
def assess_phase_readiness(
    phase_number: int,
    current_situation: str,
    metrics: str = "",
) -> dict:
    """Assess how ready a creator/brand is to advance in a specific SOP phase.

    Args:
        phase_number: Phase to assess (1-6).
        current_situation: Description of the user's current state, activities, and challenges.
        metrics: Any relevant metrics (views, revenue, team size, RPM, etc.).
    """
    phase_names = {
        1: "Brand Positioning (Deliberate Pairing)",
        2: "Content Strategy Alignment (Six Shifts)",
        3: "Influence Engineering (SPCL Framework)",
        4: "Video Structure & Production Rules",
        5: "Operational Scaling (Agency Playbook)",
        6: "Monetization Strategy",
    }
    return {
        "phase": phase_number,
        "phase_name": phase_names.get(phase_number, "Unknown"),
        "situation": current_situation,
        "metrics": metrics,
        "assessment_request": (
            f"Please provide a detailed readiness assessment for Phase {phase_number}: "
            f"{phase_names.get(phase_number)}. "
            "Score them 1-10 on implementation completeness, identify the top 3 gaps, "
            "and prescribe the exact next 3 actions to advance this phase."
        ),
    }


@beta_tool
def generate_content_plan(
    niche: str,
    current_content_type: str,
    platform: str,
    audience_size: int,
    current_rpm: float = 0.0,
    weekly_output_capacity: int = 3,
) -> dict:
    """Generate a content strategy plan applying the Six Shifts framework.

    Args:
        niche: The creator's specific niche or topic area.
        current_content_type: Description of the type of content currently being made.
        platform: Primary publishing platform (YouTube, TikTok, Podcast, etc.).
        audience_size: Current audience/subscriber count.
        current_rpm: Current Revenue Per Mille (revenue per 1,000 views). Use 0 if unknown.
        weekly_output_capacity: How many pieces of content can be produced per week.
    """
    return {
        "niche": niche,
        "platform": platform,
        "current_content": current_content_type,
        "audience_size": audience_size,
        "current_rpm": current_rpm,
        "weekly_capacity": weekly_output_capacity,
        "plan_request": (
            "Generate a 30-day content plan applying all Six Shifts. Include: "
            "1) Specific topic ideas that pass the 'pure education' test, "
            "2) Title/thumbnail strategy for clear packaging, "
            "3) Target RPM improvement and how to achieve it, "
            "4) Long-form vs short-form content ratio recommendation, "
            "5) How to introduce credentials in each piece (Stranger Test compliance), "
            "6) A weekly content calendar with specific titles."
        ),
    }


@beta_tool
def analyze_spcl_score(
    status_evidence: str,
    power_evidence: str,
    credibility_evidence: str,
    likeness_evidence: str,
    target_audience_description: str,
) -> dict:
    """Analyze SPCL (Status, Power, Credibility, Likeness) framework implementation.

    Args:
        status_evidence: How you currently demonstrate control of scarce resources or desired outcomes.
        power_evidence: Examples of actionable advice you've given that produced real results for followers.
        credibility_evidence: Third-party validation, proof, awards, or observable evidence you use.
        likeness_evidence: How you establish shared values, demographics, or identity with your audience.
        target_audience_description: Who your ideal customer is (demographics, desires, pain points).
    """
    return {
        "spcl_inputs": {
            "S_status": status_evidence,
            "P_power": power_evidence,
            "C_credibility": credibility_evidence,
            "L_likeness": likeness_evidence,
        },
        "target_audience": target_audience_description,
        "analysis_request": (
            "Score each SPCL element from 1-10 with specific reasoning. "
            "Identify the weakest element and provide 3 concrete tactics to strengthen it. "
            "Provide the #1 highest-leverage action to increase overall influence score. "
            "Calculate an estimated 'compliance probability' — how likely is the audience "
            "to follow a CTA based on current SPCL implementation."
        ),
    }


@beta_tool
def review_video_script(
    video_title: str,
    intro_content: str,
    main_content_summary: str,
    thumbnail_description: str = "",
    video_length_minutes: float = 0.0,
) -> dict:
    """Review a video concept or script against Phase 4 production rules.

    Args:
        video_title: The proposed title for the video.
        intro_content: The planned intro script or description (first 60-90 seconds).
        main_content_summary: Summary of the main content structure and talking points.
        thumbnail_description: Description of the planned thumbnail design.
        video_length_minutes: Planned video length in minutes (0 if unknown).
    """
    return {
        "title": video_title,
        "intro": intro_content,
        "main_content": main_content_summary,
        "thumbnail": thumbnail_description,
        "length_minutes": video_length_minutes,
        "review_request": (
            "Review against all Phase 4 rules: "
            "1) Packaging Check: Does thumbnail+title alignment pass the 'clear packaging' test? "
            "2) Proof/Promise/Plan Audit: Does the intro contain all three elements? Quote the exact "
            "spots where each appears or where they're missing. "
            "3) Stranger Test: Would someone who has never seen this creator understand who they are "
            "and why they should listen? "
            "4) Razzle-Dazzle Check: Are there any production elements that distract from learning? "
            "5) Pre-Production Score: Rate the depth of research and planning evident. "
            "Provide a rewritten intro that passes all checks."
        ),
    }


@beta_tool
def plan_agency_transition(
    current_phase: str,
    monthly_content_budget: float,
    current_team_size: int,
    monthly_content_volume: int,
    biggest_bottleneck: str,
) -> dict:
    """Create a detailed agency scaling transition plan based on current operational phase.

    Args:
        current_phase: Current agency phase ('solo', 'A', 'B', 'C', or 'D').
        monthly_content_budget: Monthly budget available for content production in USD.
        current_team_size: Number of people currently involved in content production.
        monthly_content_volume: Number of pieces of content published per month.
        biggest_bottleneck: The primary operational constraint right now.
    """
    phase_descriptions = {
        "solo": "No agency, doing everything yourself",
        "A": "Basic agency ($300-$5k/month) for editing and thumbnails",
        "B": "Premium agency ($15k-$30k/month) with knowledge transfer agreement",
        "C": "In-house co-creation alongside premium agency",
        "D": "Consulting-only agency relationship, mostly in-house",
    }
    return {
        "current_phase": current_phase,
        "phase_description": phase_descriptions.get(current_phase, "Unknown"),
        "budget": monthly_content_budget,
        "team_size": current_team_size,
        "monthly_volume": monthly_content_volume,
        "bottleneck": biggest_bottleneck,
        "plan_request": (
            "Create a detailed 90-day agency transition plan. Include: "
            "1) Whether to advance to the next phase or optimize the current one first, "
            "2) Specific agency types to hire and what to look for, "
            "3) Exact negotiation language for the 'knowledge transfer' clause (if Phase B), "
            "4) SOP documentation templates to implement during transition, "
            "5) Cost projections and ROI milestones to justify the investment, "
            "6) Warning signs that the agency relationship isn't working."
        ),
    }


@beta_tool
def recommend_monetization_strategy(
    monthly_audience_reach: int,
    average_rpm: float,
    niche: str,
    current_monetization: str,
    risk_tolerance: str,
    desired_involvement_level: str,
    monthly_revenue_goal: float,
) -> dict:
    """Recommend the optimal monetization strategy based on current audience and goals.

    Args:
        monthly_audience_reach: Average monthly views or listeners.
        average_rpm: Current Revenue Per Mille (revenue per 1,000 views/listeners).
        niche: Creator's content niche.
        current_monetization: Current monetization methods being used.
        risk_tolerance: Risk tolerance level ('low', 'medium', 'high').
        desired_involvement_level: Preferred operational involvement ('passive', 'semi-active', 'active').
        monthly_revenue_goal: Target monthly revenue in USD.
    """
    return {
        "audience_reach": monthly_audience_reach,
        "rpm": average_rpm,
        "niche": niche,
        "current_monetization": current_monetization,
        "risk_tolerance": risk_tolerance,
        "involvement": desired_involvement_level,
        "revenue_goal": monthly_revenue_goal,
        "strategy_request": (
            "Recommend the optimal position on the monetization continuum. "
            "For each recommended tier (Affiliates → Sponsorships → Partnerships → Own Brand): "
            "1) Revenue potential calculation based on current audience metrics, "
            "2) Estimated time to first dollar and to goal revenue, "
            "3) White Label vs Custom Formulation analysis if Own Brand is recommended, "
            "4) Specific brands or niches to partner with as affiliates or sponsors, "
            "5) What audience size/RPM thresholds to hit before advancing to the next tier, "
            "6) The single highest-ROI action to take in the next 30 days."
        ),
    }


@beta_tool
def run_brand_crisis_simulation(
    negative_event_description: str,
    brand_description: str,
    current_positive_associations: str,
    audience_size: int,
) -> dict:
    """Generate a brand crisis response plan using the Deliberate Pairing framework.

    Args:
        negative_event_description: Description of the negative brand association or crisis event.
        brand_description: Brief description of the brand and its core identity.
        current_positive_associations: Existing positive brand associations that can be amplified.
        audience_size: Current audience size (followers/subscribers).
    """
    return {
        "crisis": negative_event_description,
        "brand": brand_description,
        "positive_assets": current_positive_associations,
        "audience_size": audience_size,
        "response_request": (
            "Design a brand rehabilitation campaign using the Deliberate Pairing principle "
            "(overwhelm with positive associations — do NOT address or apologize for the negative event). "
            "Include: "
            "1) Volume of positive content needed to dilute the negative association, "
            "2) Specific positive associations to amplify based on existing brand equity, "
            "3) 30/60/90 day content cadence with specific content ideas, "
            "4) Metrics to track recovery (brand sentiment, Reach/Influence/Direction), "
            "5) What NOT to do (common mistakes that amplify crises)."
        ),
    }


# All tools collected for agent use
ALL_TOOLS = [
    assess_phase_readiness,
    generate_content_plan,
    analyze_spcl_score,
    review_video_script,
    plan_agency_transition,
    recommend_monetization_strategy,
    run_brand_crisis_simulation,
]
