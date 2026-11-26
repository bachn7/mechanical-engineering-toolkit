"""Run with streamlit run app.py."""
import math
import streamlit as st
import pandas as pd
import engineering as e

st.set_page_config(page_title='Mechanical Engineering Toolkit', page_icon='⚙️', layout='wide')
st.title('Mechanical Engineering Toolkit')
st.caption('Open-source educational calculators • SI-based models • v0.1.0')
st.sidebar.header('Calculation module')
module = st.sidebar.radio('Select a model', ['Axial loading', 'Beam bending', 'Mohr circle', 'Helical spring', 'Thermodynamics', '1D finite elements'])
st.sidebar.info('Educational use only. Verify assumptions and results independently before any safety-critical design.')

def num(label, default, min_value=None):
    return st.number_input(label, value=float(default), min_value=min_value, format='%.6f')

def results(items):
    df = pd.DataFrame(items, columns=['Quantity','Value','Unit'])
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button('Export results (CSV)', df.to_csv(index=False), 'results.csv', 'text/csv')

try:
    if module == 'Axial loading':
        st.header('Axial stress and deformation')
        st.markdown(r'Uniform prismatic bar, linear elasticity. Positive force denotes tension.')
        st.latex(r'\sigma=F/A,\quad\epsilon=\sigma/E,\quad\Delta L=\epsilon L')
        f=num('Force [N]',10000); a=num('Area [mm²]',100,0.000001); E=num('Young’s modulus [GPa]',210,0.000001); L=num('Length [mm]',1000,0.000001)
        s, strain, d=e.axial(f,a*1e-6,E*1e9,L*1e-3)
        results([('Stress',s/1e6,'MPa'),('Strain',strain,'–'),('Length change',d*1e3,'mm')])
    elif module == 'Beam bending':
        st.header('Euler–Bernoulli beam')
        support=st.selectbox('Support and load', ['simple','cantilever'], format_func=lambda x: 'Simply supported / midspan point load' if x=='simple' else 'Cantilever / tip point load')
        st.write('Rectangular cross-section, small deflection, constant modulus. Positive load acts downward.')
        f=num('Point load [N]',1000); L=num('Length [mm]',1000,0.000001)*1e-3; b=num('Width [mm]',30,0.000001)*1e-3; h=num('Height [mm]',50,0.000001)*1e-3; E=num('Young’s modulus [GPa]',210,0.000001)*1e9
        I=b*h**3/12
        m,s,d=e.beam(f,L,E,I,h/2,support)
        st.latex(r'I=bh^3/12,\quad |\sigma_{max}|=|M_{max}|h/(2I)')
        results([('Peak moment magnitude',abs(m),'N·m'),('Peak bending stress magnitude',abs(s)/1e6,'MPa'),('Peak downward deflection (signed)',d*1e3,'mm'),('Second moment of area',I*1e12,'mm⁴')])
        xs=[L*i/100 for i in range(101)]
        ys=[f*x*x*(3*L-x)/(6*E*I) if support=='cantilever' else f*min(x,L-x)*(3*L*L-4*min(x,L-x)**2)/(48*E*I) for x in xs]
        st.line_chart(pd.DataFrame({'Position [mm]':[x*1000 for x in xs],'Downward deflection [mm]':[y*1000 for y in ys]}).set_index('Position [mm]'))
    elif module == 'Mohr circle':
        st.header('Plane stress / Mohr circle')
        sx=num('Normal stress x [MPa]',80); sy=num('Normal stress y [MPa]',20); t=num('Shear stress xy [MPa]',30)
        p1,p2,r,c,vm=e.mohr(sx,sy,t)
        results([('Major in-plane principal stress',p1,'MPa'),('Minor in-plane principal stress',p2,'MPa'),('Maximum in-plane shear',r,'MPa'),('von Mises equivalent stress',vm,'MPa')])
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(); angles=[2*math.pi*i/360 for i in range(361)]
        ax.plot([c+r*math.cos(a) for a in angles],[r*math.sin(a) for a in angles]); ax.scatter([sx,sy],[t,-t]); ax.axhline(0,color='gray',linewidth=.7); ax.set(xlabel='Normal stress [MPa]',ylabel='Shear stress [MPa]',aspect='equal'); ax.grid(alpha=.25); st.pyplot(fig); plt.close(fig)
    elif module == 'Helical spring':
        st.header('Helical compression spring')
        st.write('Close-coiled, circular wire, linear elastic; no buckling, fatigue or coil clash checks.')
        f=num('Compression force [N]',100,0.0); wire=num('Wire diameter [mm]',3,0.000001)*1e-3; D=num('Mean coil diameter [mm]',25,0.000001)*1e-3; n=num('Active turns',8,0.000001); G=num('Shear modulus [GPa]',79,0.000001)*1e9
        k,d,t=e.spring(f,wire,D,n,G)
        results([('Spring rate',k/1000,'N/mm'),('Compression',d*1000,'mm'),('Wahl-corrected shear stress',t/1e6,'MPa')])
    elif module == 'Thermodynamics':
        st.header('Ideal gas and sensible heat')
        m=num('Mass [kg]',1,0.000001); R=num('Specific gas constant [J/(kg·K)]',287.05,0.000001); T=num('Absolute temperature [K]',300,0.000001); V=num('Volume [m³]',1,0.000001); cp=num('Specific heat [J/(kg·K)]',1005,0.000001); dt=num('Temperature change [K]',20)
        st.latex(r'p=mRT/V,\quad Q=mc_p\Delta T')
        st.write('Heat assumes constant specific heat, no phase change (constant-pressure gas heating).')
        results([('Absolute pressure',e.ideal_gas(m,R,T,V)/1000,'kPa'),('Sensible heat',e.sensible_heat(m,cp,dt)/1000,'kJ')])
    else:
        st.header('1D axial finite element model')
        st.write('Uniform bar, fixed left end, point force at right end, two-node linear elements. Not a general 2D/3D FEM solver.')
        f=num('Tip force [N]',10000); L=num('Length [mm]',1000,0.000001)*1e-3; A=num('Area [mm²]',100,0.000001)*1e-6; E=num('Young’s modulus [GPa]',210,0.000001)*1e9; n=st.slider('Elements',1,100,10)
        x,u,s=e.bar_fem(f,L,A,E,n); analytical=e.axial(f,A,E,L)[2]
        results([('Tip displacement (FEM)',u[-1]*1000,'mm'),('Tip displacement (analytical)',analytical*1000,'mm'),('Maximum absolute stress',max(map(abs,s))/1e6,'MPa'),('Support reaction',-f,'N')])
        df=pd.DataFrame({'Position [mm]':[v*1000 for v in x],'FEM displacement [mm]':[v*1000 for v in u],'Analytical displacement [mm]':[f*v/(A*E)*1000 for v in x]}); st.line_chart(df.set_index('Position [mm]')); st.download_button('Export nodal results',df.to_csv(index=False),'nodes.csv','text/csv')
except (ValueError, OverflowError, ZeroDivisionError) as error:
    st.error(str(error))
