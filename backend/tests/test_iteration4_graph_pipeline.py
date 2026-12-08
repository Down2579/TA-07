"""In-memory graph traversal acceptance tests (no Neo4j or Ollama required)."""
from __future__ import annotations
from copy import deepcopy
from dataclasses import replace
from unittest.mock import MagicMock, Mock
import pytest
from graph import family_retriever
from nlp.response_generator import ResponseGenerator
from pipeline.conversation_pipeline import ConversationPipeline
from pipeline.inference_pipeline import InferencePipeline


def person(pid,gender,marga='Manurung'):
    return {'id':pid,'name':pid,'gender':gender,'marga':marga,'generasi':None}


def bind_identity(fact):
    path = fact["path"]
    path_id = family_retriever.FamilyRetriever.path_identity(path["node_ids"], path["edges"])
    path["path_id"] = fact["path_id"] = path_id
    fact["fact_id"] = family_retriever.FamilyRetriever.fact_identity(fact["ego_id"], fact["target_id"], path_id)
    return fact


def make_retrieval(nodes, directions):
    edges=[]
    for a,b,direction in zip(nodes,nodes[1:],directions):
        if direction=='SPOUSE':
            edge_type='MARRIED_TO';start_id=a['id'];end_id=b['id']
        else:
            edge_type='PARENT_OF'
            start_id=b['id'] if direction=='UP' else a['id']
            end_id=a['id'] if direction=='UP' else b['id']
        edges.append({'type':edge_type,'direction':direction,'from_id':a['id'],
                      'to_id':b['id'],'start_id':start_id,'end_id':end_id,'properties':{}})
    path={'nodes':nodes,'node_ids':[n['id'] for n in nodes],
          'edges':edges,'relationship_sequence':directions,'path_length':len(edges)}
    return {'success':True,'status':'PATHS_FOUND','ego':nodes[0],'target':nodes[-1],
            'facts':[bind_identity({'ego_id':nodes[0]['id'],'target_id':nodes[-1]['id'],
                      'path':path,'family_side':'UNKNOWN',
                      'relative_role':'GRAPH_PATH','retrieval_source':'NEO4J'})],
            'provenance':{}}

class FakeRetriever:
    def __init__(self,data):self.data=data
    def retrieve(self,ego_id,target_id):
        assert ego_id==self.data['ego']['id']
        assert target_id==self.data['target']['id']
        return deepcopy(self.data)


def check(nodes,dirs):
    return InferencePipeline(FakeRetriever(make_retrieval(nodes,dirs))).run(nodes[0]['id'],nodes[-1]['id'])

@pytest.mark.parametrize('genders,directions,expected',[
    (('MALE','MALE'),('UP',),'Amang'),
    (('FEMALE','FEMALE'),('UP',),'Inang'),
    (('MALE','MALE'),('DOWN',),'Anak'),
    (('FEMALE','FEMALE'),('DOWN',),'Boru'),
    (('MALE','MALE','FEMALE'),('DOWN','DOWN'),'Pahompu Boru'),
    (('MALE','FEMALE','MALE'),('SPOUSE','UP'),'Simatua Doli'),
    (('MALE','FEMALE','FEMALE'),('SPOUSE','UP'),'Simatua Boru'),
    (('MALE','MALE','FEMALE'),('DOWN','SPOUSE'),'Parumaen'),
    (('FEMALE','FEMALE','MALE'),('DOWN','SPOUSE'),'Hela'),
    (('FEMALE','MALE','MALE','FEMALE'),('SPOUSE','UP','DOWN'),'Eda'),
    (('FEMALE','MALE','MALE','FEMALE','MALE'),('SPOUSE','UP','DOWN','SPOUSE'),'Amang Bao'),
    (('MALE','FEMALE','MALE','MALE','FEMALE'),('SPOUSE','UP','DOWN','SPOUSE'),'Inang Bao'),
    (('MALE','FEMALE','MALE','MALE','MALE'),('SPOUSE','UP','DOWN','DOWN'),'Paraman'),
    (('MALE','FEMALE','MALE','MALE','FEMALE'),('SPOUSE','UP','DOWN','DOWN'),'Maen'),
    (('MALE','MALE','MALE','FEMALE','MALE'),('UP','DOWN','DOWN','SPOUSE'),'Hela'),
    (('MALE','FEMALE','FEMALE','MALE','MALE'),('SPOUSE','UP','UP','DOWN'),'Tulang Rorobot'),
    (('MALE','FEMALE','FEMALE','MALE','MALE'),('UP','UP','UP','DOWN'),'Tulang Rorobot'),
])
def test_graph_pipeline_supported_patterns(genders,directions,expected):
    nodes=[person('P'+str(i),g) for i,g in enumerate(genders)]
    result=check(nodes,list(directions))
    assert result['success'] is True,result.get('error')
    assert result['status']=='MATCH_FOUND',result
    assert result['result']['selected_term_name']==expected,result
    assert result['result']['evidence_count']>0
    assert result['result']['candidate_count']>=1


def test_wife_brother_without_birth_order():
    nodes=[person('P'+str(i),g) for i,g in enumerate(('MALE','FEMALE','MALE','MALE'))]
    result=check(nodes,['SPOUSE','UP','DOWN'])
    assert result['success']
    assert result['status']=='MATCH_FOUND'
    assert result['result']['selected_term_id']=='PT027'


def test_no_graph_paths_provisional_scope():
    mock={'success':True,'status':'NO_PATH_FOUND','ego':person('E','MALE'),
          'target':person('T','FEMALE'),'facts':[],'provenance':{}}
    r=InferencePipeline(FakeRetriever(mock)).run('E','T')
    assert r['status']=='UNVERIFIED_KINSHIP' and r['success']
    assert r['result']['selected_term'] is None
    assert r['result']['candidates']==[]


@pytest.mark.parametrize('parent_type,spouse_type', [
    ('PARENT_OF', 'MARRIED_TO'), ('ORANG_TUA_DARI', 'PASANGAN'),
])
def test_adapter_relationship_types_and_provenance(monkeypatch, parent_type, spouse_type):
    config = replace(family_retriever.GRAPH_CONFIG, parent_relationship=parent_type,
                     spouse_relationship=spouse_type)
    monkeypatch.setattr(family_retriever, 'GRAPH_CONFIG', config)
    nodes = [person('E', 'MALE'), person('W', 'FEMALE'), person('T', 'MALE')]
    connection = MagicMock()
    session = connection.session.return_value.__enter__.return_value
    session.run.return_value = [
        {"person_id": None, "edge_table": [["r0", nodes[0], nodes[1], spouse_type, {}],
                                           ["r1", nodes[2], nodes[1], parent_type, {"birthOrder": 1}]],
         "routes": [["r0", "r1"]]},
        {"person_id": "T", "person": nodes[-1]}, {"person_id": "E", "person": nodes[0]},
    ]
    pipeline = InferencePipeline(family_retriever.FamilyRetriever(connection))
    output = pipeline.run('E', 'T')
    assert output['status'] == 'MATCH_FOUND'
    assert output['result']['selected_term_name'] == 'Simatua Doli'
    retrieval = output['stages']['family_retrieval']
    assert retrieval['provenance']['relationship_type_map'] == {
        parent_type: 'PARENT_OF', spouse_type: 'MARRIED_TO',
    }
    path = retrieval['facts'][0]['path']
    assert [(e['source_type'], e['type'], e['direction']) for e in path['edges']] == [
        (spouse_type, 'MARRIED_TO', 'SPOUSE'), (parent_type, 'PARENT_OF', 'UP'),
    ]
    assert path['edges'][1]['properties'] == {'birthOrder': 1}
    query = session.run.call_args.args[0]
    assert f':{parent_type}' in query and f'|{spouse_type}' in query


@pytest.mark.parametrize('genders,directions,status,term', [
    (['MALE', 'MALE'], ['UP'], 'MATCH_FOUND', 'Amang'),
    (['MALE', 'FEMALE', 'MALE', 'MALE'], ['SPOUSE', 'UP', 'DOWN'], 'MATCH_FOUND', 'Tunggane'),
    (['MALE', 'FEMALE', 'MALE', 'FEMALE'], ['SPOUSE', 'UP', 'DOWN'], 'INCOMPLETE', None),
])
def test_conversation_completion_preserves_inference_status(genders, directions, status, term):
    nodes = [person(f'P{i}', gender) for i, gender in enumerate(genders)]
    ego, target = nodes[0]['id'], nodes[-1]['id']
    parser = Mock()
    parser.parse.return_value = {
        'success': True, 'status': 'PARSED',
        'extraction': {'intent': 'RELATIONSHIP_QUERY', 'ego_name': ego, 'target_name': target},
    }
    resolver = Mock()
    resolver.resolve_many.return_value = {
        'ego': {'status': 'RESOLVED', 'person_id': ego},
        'target': {'status': 'RESOLVED', 'person_id': target},
    }
    pipeline = ConversationPipeline(parser, resolver,
                                    InferencePipeline(FakeRetriever(make_retrieval(nodes, directions))),
                                    ResponseGenerator(Mock()))
    output = pipeline.run(f'Apa hubungan {ego} dengan {target}?')
    assert output['status'] == 'COMPLETED'
    assert output['inference']['status'] == status
    assert output['inference']['result']['selected_term_name'] == term
