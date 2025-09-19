# POML_TEMPLATES.md

## Reusable POML Templates

### Basic Task Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <title>{{TITLE}}</title>
    <emoji>{{EMOJI}}</emoji>
    <current_sweep>{{SWEEP}}</current_sweep>
    <generated>{{TIMESTAMP}}</generated>
  </metadata>
  
  <section title="Overview">
    <document src="pieces/*/description.md" glob="true" first="true"/>
  </section>
  
  <section title="Requirements">
    <document src="pieces/*/acceptance_criteria.md" glob="true" first="true"/>
  </section>
  
  <section title="Progress">
    <document src="pieces/*/progress*.md" glob="true" sort="name"/>
  </section>
  
  <section title="Implementation">
    <if condition="exists:pieces/*/implementation*.md">
      <document src="pieces/*/implementation*.md" glob="true" latest="true"/>
    </if>
  </section>
  
  <section title="Testing">
    <if condition="exists:pieces/*/test*.md">
      <document src="pieces/*/test*.md" glob="true"/>
    </if>
  </section>
</poml>
```

### Feature Development Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <type>feature</type>
    <feature_name>{{FEATURE_NAME}}</feature_name>
  </metadata>
  
  <!-- User-facing documentation -->
  <section title="Feature Overview" class="user-docs">
    <document src="pieces/*/feature_description.md" glob="true" first="true"/>
    <document src="pieces/*/user_stories.md" glob="true"/>
  </section>
  
  <!-- Technical specification -->
  <section title="Technical Design" class="tech-docs">
    <subsection title="Architecture">
      <document src="pieces/*/architecture.md" glob="true"/>
    </subsection>
    <subsection title="API Design">
      <document src="pieces/*/api_design.md" glob="true"/>
    </subsection>
    <subsection title="Database Schema">
      <document src="pieces/*/database_schema.md" glob="true"/>
    </subsection>
  </section>
  
  <!-- Implementation tracking -->
  <section title="Implementation Progress">
    <foreach src="pieces/*/progress_sweep*.md" glob="true" as="progress">
      <subsection title="Sweep {{progress.sweep_number}}">
        <document src="{{progress.path}}"/>
      </subsection>
    </foreach>
  </section>
  
  <!-- Quality assurance -->
  <section title="Quality Assurance">
    <document src="pieces/*/test_plan.md" glob="true"/>
    <document src="pieces/*/test_results*.md" glob="true" sort="name:desc"/>
    <document src="pieces/*/performance_metrics.md" glob="true"/>
  </section>
  
  <!-- Documentation -->
  <section title="Documentation">
    <document src="pieces/*/user_guide.md" glob="true"/>
    <document src="pieces/*/api_documentation.md" glob="true"/>
    <document src="pieces/*/deployment_notes.md" glob="true"/>
  </section>
</poml>
```

### Bug Fix Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <type>bugfix</type>
    <severity>{{SEVERITY}}</severity>
    <affected_version>{{VERSION}}</affected_version>
  </metadata>
  
  <section title="Bug Report" class="critical">
    <document src="pieces/*/bug_description.md" required="true"/>
    <document src="pieces/*/reproduction_steps.md" required="true"/>
    <document src="pieces/*/expected_vs_actual.md"/>
  </section>
  
  <section title="Investigation">
    <document src="pieces/*/root_cause_analysis.md"/>
    <document src="pieces/*/affected_components.md"/>
  </section>
  
  <section title="Fix">
    <document src="pieces/*/fix_approach.md"/>
    <document src="pieces/*/code_changes.md"/>
    <document src="pieces/*/test_coverage.md"/>
  </section>
  
  <section title="Verification">
    <document src="pieces/*/regression_tests.md"/>
    <document src="pieces/*/verification_results.md"/>
  </section>
  
  <section title="Release Notes">
    <template>
      ## Fixed Issues
      - {{BUG_ID}}: {{BUG_TITLE}}
      
      ## Impact
      <document src="pieces/*/user_impact.md" inline="true"/>
      
      ## Upgrade Notes
      <document src="pieces/*/upgrade_notes.md" inline="true"/>
    </template>
  </section>
</poml>
```

### Research/Spike Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <type>research</type>
    <research_question>{{QUESTION}}</research_question>
  </metadata>
  
  <section title="Research Question">
    <document src="pieces/*/research_question.md"/>
    <document src="pieces/*/hypothesis.md"/>
  </section>
  
  <section title="Background">
    <document src="pieces/*/context.md"/>
    <document src="pieces/*/prior_art.md"/>
  </section>
  
  <section title="Investigation">
    <foreach src="pieces/*_experiment/summary.md" glob="true" as="exp">
      <subsection title="{{exp.name}}">
        <document src="{{exp.path}}"/>
      </subsection>
    </foreach>
  </section>
  
  <section title="Findings">
    <document src="pieces/*/key_findings.md"/>
    <document src="pieces/*/data_analysis.md"/>
    <document src="pieces/*/benchmarks.md"/>
  </section>
  
  <section title="Recommendations">
    <document src="pieces/*/recommendations.md"/>
    <document src="pieces/*/next_steps.md"/>
    <document src="pieces/*/risks.md"/>
  </section>
</poml>
```

### Refactoring Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <type>refactoring</type>
    <scope>{{SCOPE}}</scope>
  </metadata>
  
  <section title="Refactoring Overview">
    <document src="pieces/*/refactoring_goals.md"/>
    <document src="pieces/*/current_state.md"/>
    <document src="pieces/*/target_state.md"/>
  </section>
  
  <section title="Impact Analysis">
    <document src="pieces/*/affected_files.md"/>
    <document src="pieces/*/dependency_analysis.md"/>
    <document src="pieces/*/risk_assessment.md"/>
  </section>
  
  <section title="Implementation Plan">
    <foreach src="pieces/phase_*/plan.md" glob="true" sort="name" as="phase">
      <subsection title="{{phase.title}}">
        <document src="{{phase.path}}"/>
      </subsection>
    </foreach>
  </section>
  
  <section title="Progress">
    <document src="pieces/*/progress*.md" glob="true" sort="name:desc"/>
  </section>
  
  <section title="Validation">
    <document src="pieces/*/backwards_compatibility.md"/>
    <document src="pieces/*/performance_comparison.md"/>
    <document src="pieces/*/test_coverage_delta.md"/>
  </section>
</poml>
```

### Multi-Stage Task Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <total_stages>{{STAGE_COUNT}}</total_stages>
    <current_stage>{{CURRENT_STAGE}}</current_stage>
  </metadata>
  
  <!-- Dynamic stage sections -->
  <foreach from="1" to="{{STAGE_COUNT}}" as="stage_num">
    <section title="Stage {{stage_num}}: {{stage_{{stage_num}}_name}}">
      <class value="{{stage_num <= CURRENT_STAGE ? 'complete' : 'pending'}}"/>
      
      <if condition="exists:pieces/stage_{{stage_num}}_*/">
        <document src="pieces/stage_{{stage_num}}_plan/plan.md"/>
        <document src="pieces/stage_{{stage_num}}_progress/*.md" glob="true"/>
        <document src="pieces/stage_{{stage_num}}_results/results.md"/>
      </if>
      
      <else>
        <template>
          *Stage {{stage_num}} not yet started*
        </template>
      </else>
    </section>
  </foreach>
  
  <!-- Summary across all stages -->
  <section title="Overall Progress">
    <template>
      ## Completed Stages: {{CURRENT_STAGE}}/{{STAGE_COUNT}}
      
      <progress value="{{CURRENT_STAGE}}" max="{{STAGE_COUNT}}"/>
    </template>
    
    <document src="pieces/*/milestone*.md" glob="true"/>
  </section>
</poml>
```

### LLM Collaboration Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <collaboration_mode>llm_assisted</collaboration_mode>
  </metadata>
  
  <!-- Human-provided specs -->
  <section title="Requirements" class="human-input">
    <document src="pieces/*/requirements.md" author="human"/>
    <document src="pieces/*/constraints.md" author="human"/>
  </section>
  
  <!-- LLM work -->
  <section title="LLM Implementation">
    <foreach src="pieces/*/llm_attempt_*.md" glob="true" as="attempt">
      <subsection title="Attempt {{attempt.number}}">
        <metadata>
          <llm_model>{{attempt.model}}</llm_model>
          <confidence>{{attempt.confidence}}</confidence>
        </metadata>
        <document src="{{attempt.path}}"/>
      </subsection>
    </foreach>
  </section>
  
  <!-- Human review -->
  <section title="Review Feedback">
    <document src="pieces/*/human_review*.md" glob="true" author="human"/>
  </section>
  
  <!-- Convergence -->
  <section title="Final Solution">
    <document src="pieces/*/final_implementation.md"/>
    <document src="pieces/*/verification.md"/>
  </section>
</poml>
```

### Dashboard Template

```xml
<?xml version="1.0" encoding="UTF-8"?>
<poml>
  <metadata>
    <task_id>{{TASK_ID}}</task_id>
    <type>dashboard</type>
    <auto_refresh>true</auto_refresh>
  </metadata>
  
  <section title="Status Overview" class="dashboard-header">
    <template>
      # {{TITLE}} {{EMOJI}}
      
      **Status:** {{STATUS}}  
      **Sweep:** {{CURRENT_SWEEP}}/{{MAX_SWEEP}}  
      **Last Updated:** {{LAST_UPDATE}}  
      **Assignee:** {{ASSIGNEE}}  
    </template>
  </section>
  
  <section title="Key Metrics" class="metrics-grid">
    <grid columns="3">
      <metric title="Progress" value="{{PROGRESS_PERCENT}}%" type="progress"/>
      <metric title="Tests Passing" value="{{TEST_PASS_RATE}}%" type="gauge"/>
      <metric title="Code Coverage" value="{{COVERAGE}}%" type="gauge"/>
      <metric title="Performance" value="{{PERF_SCORE}}" type="score"/>
      <metric title="Bugs Found" value="{{BUG_COUNT}}" type="count"/>
      <metric title="Time Spent" value="{{TIME_HOURS}}h" type="time"/>
    </grid>
  </section>
  
  <section title="Recent Activity" class="timeline">
    <foreach src="pieces/*/activity_*.md" glob="true" sort="name:desc" limit="5" as="activity">
      <timeline-item timestamp="{{activity.timestamp}}">
        <document src="{{activity.path}}" summary="true"/>
      </timeline-item>
    </foreach>
  </section>
  
  <section title="Blockers" class="alerts">
    <if condition="exists:pieces/*/blockers.md">
      <alert type="warning">
        <document src="pieces/*/blockers.md" glob="true" latest="true"/>
      </alert>
    </if>
  </section>
</poml>
```

### Advanced POML Features

#### Conditional Rendering
```xml
<if condition="SWEEP > 2">
  <section title="Extended Progress">
    <document src="pieces/*/extended_progress.md"/>
  </section>
</if>
```

#### Dynamic Includes
```xml
<foreach src="pieces/*/component_*.md" glob="true" as="component">
  <section title="{{component.title}}">
    <document src="{{component.path}}"/>
  </section>
</foreach>
```

#### Inheritance
```xml
<poml extends="../_pieces/templates/base_task.poml">
  <override section="Requirements">
    <!-- Custom requirements section -->
  </override>
</poml>
```

#### Variables and Computation
```xml
<variables>
  <var name="total_tests" value="{{count:pieces/*/test_*.md}}"/>
  <var name="passed_tests" value="{{count:pieces/*/test_pass_*.md}}"/>
  <var name="pass_rate" value="{{passed_tests / total_tests * 100}}"/>
</variables>

<template>
  Test Pass Rate: {{pass_rate | round:2}}%
</template>
```

### Using Templates

#### Set Default Template
```bash
# Configure default template for new tasks
sweep config set task_template feature_development

# Or per task type
sweep config set templates.bug bug_fix
sweep config set templates.feature feature_development
```

#### Apply Template to Existing Task
```bash
# Change template
sweep task set-template T-2025-0042 feature_development

# Regenerate bundle with new template
sweep bundle T-2025-0042
```

#### Create Custom Template
```bash
# Create from existing task
sweep template create my_template --from-task T-2025-0042

# Edit template
sweep template edit my_template

# Use in new tasks
sweep task create "New task" --template my_template
```

### Template Best Practices

1. **Keep Templates DRY** - Use inheritance for common sections
2. **Use Semantic Sections** - Clear, meaningful section titles
3. **Handle Missing Pieces** - Use conditionals for optional pieces
4. **Version Templates** - Track template changes in git
5. **Document Variables** - Clear variable names and comments
6. **Test with Real Data** - Validate templates with actual tasks