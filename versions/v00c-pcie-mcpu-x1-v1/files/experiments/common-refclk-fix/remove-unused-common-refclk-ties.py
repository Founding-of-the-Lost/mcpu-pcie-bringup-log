import copy
PINS=('GTNORTHREFCLK0','GTNORTHREFCLK1','GTSOUTHREFCLK0','GTSOUTHREFCLK1')
def transform(design):
    out=copy.deepcopy(design);changes=[]
    for mn,m in out['modules'].items():
        for cn,c in m.get('cells',{}).items():
            if c['type']!='GTXE2_COMMON':continue
            assert c['connections'].get('QPLLREFCLKSEL')==['1','0','0'], 'Only fixed local GTREFCLK0 selection is supported'
            assert c['parameters'].get('SIM_QPLLREFCLK_SEL')=='001', 'Simulation selection mismatch'
            assert len(c['connections'].get('GTREFCLK0',[]))==1 and isinstance(c['connections']['GTREFCLK0'][0],int), 'Active clock missing'
            for pin in PINS:
                assert c['connections'].get(pin)==['0'], 'Only explicit zero ties can be omitted'
                assert c['port_directions'].get(pin)=='input'
                del c['connections'][pin];del c['port_directions'][pin]
                changes.append({'module':mn,'cell':cn,'pin':pin})
    assert len(changes)==4, 'Expected exactly one COMMON block'
    return out,changes
