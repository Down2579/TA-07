"""Acceptance tests for TuturIn Iterasi 4. No external services required."""
from __future__ import annotations
from copy import deepcopy

import pytest
from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_parent_evidence_contract import father_witness
from tests.test_pt013 import family
import tuturin_rule_engine
from config import RuleEngineConfig

from tuturin_rule_engine import PartuturanRuleEngine, RULES, run_engine_tests
from engine.relationship_code_mapper import RelationshipCodeMapper
from engine.inference_engine import InferenceEngine, create_inference_engine
from domain.provisional import possibilities_from_clan
from nlp.relationship_query_normalizer import explicit_pair
from nlp.response_generator import ResponseGenerator


def base(**overrides):
    data = {
        'fact_id':'T001','ego_id':'ANA','target_id':'BIMA',
        'ego_gender':'FEMALE','target_gender':'MALE',
        'ego_clan':'Manurung','target_clan':'Manurung',
        'same_clan':True, 'generation_distance':1,
        'family_side':'NOT_APPLICABLE','marital_relation':'NONE',
        'path_id':'P-TEST-001',
    }
    data.update(overrides)
    return data


def descendant(**overrides):
    fact = base(**overrides)
    ids = [fact["ego_id"], fact["target_id"]]
    genders = [fact["ego_gender"], fact["target_gender"]]
    if fact["generation_distance"] == 2:
        ids.insert(1, "CHILD")
        genders.insert(1, "FEMALE")
    nodes = [person(i, g) for i, g in zip(ids, genders)]
    path = make_retrieval(nodes, ["DOWN"] * (len(nodes) - 1))["facts"][0]["path"]
    path["path_id"] = fact["path_id"]
    return dict(fact, path=path)


def run_mapped(fact):
    mapped = RelationshipCodeMapper().map_fact(fact)
    mapping_result = {'facts':[mapped]}
    result = InferenceEngine().infer(mapping_result,ego_id=fact['ego_id'],target_id=fact['target_id'])
    return mapped, result


def pair(out):
    return out['inference']['results'][0]


@pytest.mark.parametrize('ego_gender,target_gender', [('MALE','FEMALE'),('FEMALE','MALE')])
def test_ito_requires_verified_path(ego_gender,target_gender):
    f=base(relationship_type_code='SIBLING', generation_distance=0,
           ego_gender=ego_gender,target_gender=target_gender,relative_age='UNKNOWN')
    mapped,result=run_mapped(f)
    assert mapped['mapping_status']=='INCOMPLETE'
    assert pair(result)['status']=='INCOMPLETE'
    assert pair(result)['selected_term_id'] is None


def test_conflicting_clan_claim_invalid():
    f=base(relationship_type='SAME_CLAN_OPPOSITE_GENDER',
           generation_distance=0, target_gender='MALE',same_clan=True,
           target_clan='Sihombing')
    r=PartuturanRuleEngine().infer([f]);assert r['status']=='INVALID_INPUT'
    assert 'bertentangan' in r['invalid_facts'][0]['errors'][0]


@pytest.mark.parametrize('ego_gender', ['MALE','FEMALE'])
@pytest.mark.parametrize('target_gender,expected', [('MALE','Anak'),('FEMALE','Boru')])
def test_parent_perspective_child(ego_gender,target_gender,expected):
    m,r=run_mapped(descendant(relationship_type_code='DESCENDANT',generation_distance=1,
                        ego_gender=ego_gender,target_gender=target_gender))
    assert m['mapping_status']=='MAPPED'
    assert r['success']
    assert pair(r)['selected_term_name']==expected
    assert pair(r)['status']=='MATCH_FOUND'
    assert r['adaptation']['facts'][0]['generation_distance']==1


@pytest.mark.parametrize('target_gender,expected,code', [('MALE','Pahompu Baoa','PT032'),('FEMALE','Pahompu Boru','PT033')])
def test_specific_grandchild_only(target_gender,expected,code):
    m,r=run_mapped(descendant(relationship_type_code='DESCENDANT',generation_distance=2,
                        target_gender=target_gender,family_side='NOT_APPLICABLE'))
    assert m['mapping_status']=='MAPPED'
    p=pair(r)
    assert p['status']=='MATCH_FOUND'
    assert p['selected_term_name']==expected
    assert p['selected_term_id']==code
    assert p['alternative_term_ids']==[]
    assert r['status']=='MATCH_FOUND'  # multi evidence must not demote to provisional


def test_sibling_child_generation_one():
    from tests.test_sibling_child_contract import family
    witness, = family('PT038-R02')['facts']
    m,r=run_mapped(base(**witness, relationship_type_code='SIBLING_CHILD',
                        sibling_gender='MALE',sibling_id='S', ego_gender='MALE',target_gender='MALE'))
    assert m['mapped_relationship_code']=='BROTHER_SON'
    assert r['adaptation']['facts'][0]['generation_distance']==1
    assert pair(r)['selected_term_name']=='Anak'


def test_inverse_parent_child_has_different_perspective():
    # A sees B as father; B sees A as son: different term, same edges reversed.
    f_forward=base(ego_id='CHILD',target_id='FATHER',relationship_type='FATHER',
                   ego_gender='MALE',target_gender='MALE',lineage='PATERNAL',marital_relation='NONE',generation_distance=1)
    f_reverse=descendant(ego_id='FATHER',target_id='CHILD',relationship_type_code='DESCENDANT',
                   ego_gender='MALE',target_gender='MALE',generation_distance=1)
    parent=PartuturanRuleEngine().infer([father_witness(f_forward)]); assert parent['results'][0]['selected_term_name']=='Amang'
    _,child=run_mapped(f_reverse); assert pair(child)['selected_term_name']=='Anak'


def test_rule_registry_has_all_active_codes():
    codes = {r['relationship_type'] for r in RULES if r.get('enabled') and not r.get('unresolved')}
    assert not (codes - set(InferenceEngine.RELATIONSHIP_CODE_MAP.values()))


def test_son_rule_for_clans_outside_documentation_sources():
    f=descendant(ego_clan='OutsideA',target_clan='OutsideB',same_clan=False,relationship_type='SON',target_gender='MALE')
    result = PartuturanRuleEngine().infer([f])
    assert result['status'] == 'MATCH_FOUND'
    assert result['results'][0]['candidates'][0]['rule_ids'] == ['PT038-R01']


def test_same_clan_without_path_is_explicitly_unverified():
    result=possibilities_from_clan({'marga':'Manurung','gender':'MALE'},
                                   {'marga':'Manurung','gender':'FEMALE'})
    assert result['status']=='UNVERIFIED_KINSHIP'
    assert result['selected_term'] is None
    assert result['candidates']==[]


def test_unknown_lineage_no_candidate_invention():
    result=possibilities_from_clan({'marga':'Sihombing','gender':'MALE'},
                                   {'marga':'Sihombing','gender':'MALE'})
    assert result['status']=='UNVERIFIED_KINSHIP'
    assert result['candidates']==[]
    assert result['required_clarification']


@pytest.mark.parametrize('q', [
    'Apa hubungan Ana dengan Bima?',
    'Bagaimana hubungan Ana dengan Bima?',
    'Bima itu apanya Ana?',
    'Ana memanggil Bima apa?',
    'Bima bagi Ana disebut apa?',
])
def test_question_paraphrases_same_pair(q):
    assert explicit_pair(q)==('Ana','Bima')


def test_question_reversal_not_silent_alias():
    assert explicit_pair('Apa hubungan Ana dengan Bima?')==('Ana','Bima')
    assert explicit_pair('Apa hubungan Bima dengan Ana?')==('Bima','Ana')
    assert explicit_pair('Hubungan mereka apa?') is None


def test_invalid_mapping_is_not_execution_failure():
    fact=base(relationship_type_code='SIBLING',generation_distance=0,
              target_gender='MALE',ego_gender='FEMALE',same_clan=False,
              target_clan='Sihombing')
    mapped,r=run_mapped(fact)
    assert mapped['mapping_status']=='INCOMPLETE'
    assert r['success'] is True and r['status']=='INCOMPLETE'


def test_master_rule_builtin_passes():
    r=run_engine_tests()
    assert r['success'],[x for x in r['tests'] if not x['passed']]


def test_deterministic_response_no_model_answer():
    class FakeModel:
        def chat(self, *args, **kwargs):
            raise AssertionError('Model tidak boleh memutuskan istilah')
    gen=ResponseGenerator(FakeModel())
    m,r=run_mapped(descendant(relationship_type_code='DESCENDANT',generation_distance=2,
                        target_gender='FEMALE'))
    # ResponseGenerator takes the conversation/pipeline's final result shape.
    p=pair(r)
    response=gen.generate({'status':p['status'],'result':p},question='Apa hubungan Ana dengan Bima?')
    assert response['success'] and 'Pahompu Boru' in response['answer']
    assert 'Pahompu' in response['answer'] and 'alternatif' not in response['answer']
    assert response['attempts']==0


@pytest.mark.parametrize('source', ['MANURUNG', 'SIHOMBING'])
@pytest.mark.parametrize('rule', [r for r in RULES if r.get('enabled') and not r.get('unresolved')],
                         ids=lambda r: r['rule_id'])
def test_every_active_master_rule_is_individually_satisfiable(rule, source):
    """Synthetic rule-unit reachability, not proof that a graph path generates the code."""
    fact = {
        'fact_id': f"CONTRACT-{source}-{rule['rule_id']}",
        'ego_id': f"E-{rule['rule_id']}",
        'target_id': f"T-{rule['rule_id']}",
        'relationship_type': rule['relationship_type'],
        'ego_gender': 'MALE',
        'target_gender': 'MALE',
        'ego_clan': source.title(),
        'target_clan': source.title(),
        'same_clan': True,
        'source': source,
        'generation_distance': rule['generation_distance'],
    }
    for field in ('target_gender', 'ego_gender', 'lineage', 'relative_age', 'marital_relation'):
        if field not in rule:
            continue
        expected = rule[field]
        if isinstance(expected, list):
            expected = expected[0]
        if expected == 'ANY':
            expected = 'MALE' if 'gender' in field else 'OLDER'
        fact[field] = expected

    from tests.test_affinal_contract import CASES, route as affinal_route
    from tests.test_sibling_child_contract import CASES as child_rules, family as child_family
    from tests.test_integrated_family import CASES as integrated_rules, route as integrated_route, direct_fact
    from tests.test_parent_evidence_contract import CASES as parent_rules, fact_for, route as parent_route
    if rule['rule_id'] == 'PT009-R02':
        assert PartuturanRuleEngine().infer([fact])['results'][0]['status'] == 'INCOMPLETE'
        return
    if rule['relationship_type'] == 'COUSIN_CHILD':
        from tests.test_cousin_child import ROWS, graph, direct_fact as cousin_child_fact
        child = 'M' if rule['target_gender'] == 'MALE' else 'F'
        row = next(row for row in ROWS if rule['rule_id'] in row[-2:])
        fact.update(cousin_child_fact(graph(row, child)))
    elif rule['rule_id'] in parent_rules:
        fact.update(fact_for(rule, parent_route(rule['rule_id'])))
    elif rule['rule_id'] in integrated_rules:
        fact.update(direct_fact(rule['rule_id'], integrated_route(rule['rule_id'])['facts'][0]))
    elif rule['rule_id'] in child_rules:
        fact.update(child_family(rule['rule_id'])['facts'][0])
    elif rule['rule_id'] in CASES:
        fact.update(affinal_route(rule['rule_id'])['facts'][0])
    elif rule['term_id'] in ('PT016', 'PT017', 'PT018', 'PT019', 'PT020', 'PT021'):
        from tests.test_seniority_contract import route
        suffix = rule['rule_id'][-2:]
        branch = {'01': 'sibling', '02': ('MALE', 'MALE'), '03': ('FEMALE', 'FEMALE'),
                  '04': ('MALE', 'MALE')}[suffix]
        if suffix != '04':
            fact['ego_gender'] = fact['target_gender']
        data = route(branch, fact['ego_gender'], fact['relative_age'], suffix == '04')
        fact.update(data['facts'][0])
    elif rule['term_id'] in ('PT001', 'PT002', 'PT034', 'PT035'):
        parent_gender = {'PATERNAL': 'MALE', 'MATERNAL': 'FEMALE'}.get(fact.get('lineage'))
        nodes = [person(fact['ego_id'], fact['ego_gender']), person('P', parent_gender),
                 person(fact['target_id'], fact['target_gender'])]
        route = make_retrieval(nodes, ['UP', 'UP'])['facts'][0]
        fact.update(path=route['path'], path_id=route['path_id'])
    elif rule['rule_id'] in ('PT013-R01', 'PT013-R02'):
        nodes = [person(fact['ego_id'], fact['ego_gender']), person('P', 'FEMALE'),
                 person(fact['target_id'], fact['target_gender'])]
        route = make_retrieval(nodes, ['UP', 'DOWN'])['facts'][0]
        fact.update(path=route['path'], path_id=route['path_id'])
    elif rule['term_id'] in ('PT013', 'PT014', 'PT015', 'PT026'):
        if rule['relationship_type'] == 'HUSBAND_SISTER':
            nodes = [person(i, g) for i, g in zip('EHPT', ('FEMALE', 'MALE', 'MALE', 'FEMALE'))]
            routes = make_retrieval(nodes, ['SPOUSE', 'UP', 'DOWN'])['facts']
        else:
            branch = 'MF' if rule['lineage'] == 'PATERNAL' else 'FM'
            genders = fact['ego_gender'][0] + fact['target_gender'][0]
            routes = family(branch, True, genders, source, 'unknown', False)['facts']
        fact.update(routes[0])
        fact.update(parent_sibling_spouse_id='Y', supporting_family_paths=routes[1:])

    result = PartuturanRuleEngine().infer([fact])
    reached = {
        hit['rule_id']
        for pair in result.get('results', [])
        for candidate in pair.get('candidates', [])
        for hit in candidate.get('evidence', [])
        if 'rule_id' in hit
    }
    assert rule['rule_id'] in reached, (source, rule['rule_id'], result['status'], reached)


@pytest.mark.parametrize('configured,override,eligible', [
    (False, None, False), (True, None, True), (True, False, False),
])
def test_pending_configuration_reaches_evaluator(monkeypatch, configured, override, eligible):
    monkeypatch.setenv('RULE_INCLUDE_PENDING', str(configured))
    monkeypatch.setattr('engine.inference_engine.RULE_ENGINE_CONFIG', RuleEngineConfig.from_env())
    # Use an isolated copy so the production repository retains its exact statuses.
    pending_rules = deepcopy(RULES)
    son_rule = next(rule for rule in pending_rules if rule['relationship_type'] == 'SON')
    son_rule['validation_status'] = 'PENDING'
    monkeypatch.setattr(tuturin_rule_engine, 'RULES', pending_rules)
    engine = create_inference_engine(include_pending=override)
    fact = RelationshipCodeMapper().map_fact(descendant(relationship_type_code='DESCENDANT'))
    result = engine.infer({'facts': [fact]}, ego_id='ANA', target_id='BIMA')
    decision = pair(result)
    if eligible:
        assert decision['status'] == result['status'] == 'PROVISIONAL_MATCH'
        assert decision['selected_term_id'] == son_rule['term_id']
    else:
        assert decision['selected_term_id'] is None
        assert decision['status'] == result['status'] == 'RULES_NOT_ELIGIBLE'


@pytest.mark.parametrize('enabled,unresolved', [(False, False), (True, True), (False, True)])
def test_ineligible_rule_cannot_select_a_term(enabled, unresolved):
    rule = deepcopy(next(rule for rule in RULES if rule['relationship_type'] == 'SON'))
    rule.update(enabled=enabled, unresolved=unresolved)
    engine = PartuturanRuleEngine(rules=[rule], include_pending=True, include_unresolved=True)
    result = engine.infer([base(relationship_type='SON')])
    assert result['results'][0]['selected_term_id'] is None
    assert result['results'][0]['candidates'] == []
    evaluator = engine.inference_engine.evaluator
    rejected = evaluator.evaluate_rule(base(relationship_type='SON'), rule)
    assert rejected['rule_id'] == rule['rule_id']
    assert rejected['status'] == ('RULE_UNRESOLVED' if unresolved else 'RULE_DISABLED')


@pytest.mark.parametrize('source,normalized', [('', ''), ('Arsip keluarga', 'ARSIP_KELUARGA')])
def test_documentation_sources_are_separate_from_fact_provenance(source, normalized):
    engine = PartuturanRuleEngine()
    fact = base(relationship_type='FATHER', target_gender='MALE', lineage='PATERNAL',
                marital_relation='NONE', ego_clan='Lumbantoruan', target_clan='Nababan',
                same_clan=False, source=source)
    result = engine.infer([father_witness(fact)])
    assert result['status'] == 'MATCH_FOUND'
    hit, = result['results'][0]['candidates'][0]['evidence']
    assert hit['rule_id'] == 'PT011-R01'
    assert hit['rule_sources'] == engine.get_rule(hit['rule_id'])['sources']
    assert hit['term_sources'] == engine.get_term('PT011')['sources']
    assert hit['source'] == normalized


@pytest.mark.parametrize('target_clan', ['Lumbantoruan', 'Nababan'])
def test_legacy_clan_code_cannot_establish_ito(target_clan):
    engine = PartuturanRuleEngine()
    fact = base(relationship_type='SAME_CLAN_OPPOSITE_GENDER', generation_distance=0,
                ego_gender='MALE', target_gender='FEMALE', ego_clan='Lumbantoruan',
                target_clan=target_clan, mother_clan='Nababan', same_clan=None)
    validated = engine.inference_engine.validator.validate(fact)
    assert validated['valid']
    rule = engine.get_rule('PT013-R01')
    evaluation = engine.inference_engine.evaluator.evaluate_rule(validated['fact'], rule)
    assert evaluation['rule_id'] == 'PT013-R01'
    assert not evaluation['matched']
    assert evaluation['mismatched_fields'] == ['relationship_type']
