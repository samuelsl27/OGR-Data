"""Spanish of the core registry labels (spec 024).

Criteria, parameter (field) labels, enum options and table columns of
``core.models``; failure-state, stress-path and test-simulation types;
seepage, loading and strain options; calibration labels; point symbols;
report sections; rock mass modulus methods; Cam-Clay elastic options.
The English label is the key (``tr(field.label)``); the stored value stays
English. Labels that read the same in Spanish (Axial, Lateral, Vertical,
Kappa, Lambda, OCR, Simplex, Levenberg-Marquardt, Phi r...) are not listed.
"""

ES = {
    # ------------------------------------------------------------ criteria
    "Generalized Hoek Brown": "Hoek Brown generalizado",
    "Modified Cam-Clay": "Cam-Clay modificado",
    "Softening Hardening": "Ablandamiento-endurecimiento",
    "Power Curve": "Curva potencial",
    # ----------------------------------------------------------- parameters
    "Material Type": "Tipo de material",
    "Plastic": "Plástico",
    "Elastic": "Elástico",
    "Peak Cohesion": "Cohesión de pico",
    "Peak Friction Angle": "Ángulo de rozamiento de pico",
    "Peak Tensile Strength": "Resistencia a tracción de pico",
    "Set Residual to Peak": "Residual igual a pico",
    "Residual Tensile Strength": "Resistencia a tracción residual",
    "Residual Cohesion": "Cohesión residual",
    "Residual Friction Angle": "Ángulo de rozamiento residual",
    "Dilation Angle": "Ángulo de dilatancia",
    "Compressive Strength": "Resistencia a compresión",
    "mb Parameter": "Parámetro mb",
    "s Parameter": "Parámetro s",
    "Residual mb Parameter": "Parámetro mb residual",
    "Residual s Parameter": "Parámetro s residual",
    "Dilation Parameter": "Parámetro de dilatancia",
    "Peak q Parameter": "Parámetro q de pico",
    "Peak k Parameter": "Parámetro k de pico",
    "Residual q Parameter": "Parámetro q residual",
    "Residual k Parameter": "Parámetro k residual",
    "Define by": "Definir por",
    "UCS of intact rock": "RCS de la roca intacta",  # RCS: resistencia a compresión simple (short for the form)
    "Intact modulus Ei": "Módulo de la roca intacta Ei",
    "Erm method": "Método de Erm",
    "GSI Residual": "GSI residual",
    "mi Residual": "mi residual",
    "D Residual": "D residual",
    "mb Residual": "mb residual",  # spec 028
    "s Residual": "s residual",
    "a Residual": "a residual",
    "Tensile Cutoff Type": "Tipo de límite de tracción",
    "None": "Ninguno",
    # Cam-Clay / Modified Cam-Clay
    "Critical State Slope": "Pendiente de estado crítico",
    "Specific Volume Reference": "Referencia del volumen específico",
    "Normal Compression Line (N)": "Línea de compresión normal (N)",
    "Critical State Line (Gamma)": "Línea de estado crítico (Gamma)",
    "Specific Volume at Unit Pressure": "Volumen específico a presión unitaria",
    "Initial State of Consolidation": "Estado inicial de consolidación",
    "Preconsolidation Pressure (Po)": "Presión de preconsolidación (Po)",
    "Overconsolidation Ratio": "Razón de sobreconsolidación",
    "Preconsolidation Stress": "Tensión de preconsolidación",
    # Softening-Hardening
    "Cone Hardening Type": "Tipo de endurecimiento del cono",
    "Hyperbolic": "Hiperbólico",
    "Tabular": "Tabulado",
    "Hardening Property": "Propiedad de endurecimiento",
    "Cone Hardening Table": "Tabla de endurecimiento del cono",
    "Plastic Deviatoric Strain": "Deformación plástica desviadora",
    "Friction Angle (deg)": "Ángulo de rozamiento (deg)",
    "Cohesion": "Cohesión",
    "Cone Dilation Type": "Tipo de dilatancia del cono",
    "Compaction-Dilation": "Compactación-dilatancia",
    "Cap Type": "Tipo de casquete",
    "Elliptical": "Elíptico",
    "Cap Hardening Type": "Tipo de endurecimiento del casquete",
    "Initial Mean Stress": "Tensión media inicial",
    "Cap Hardening Table": "Tabla de endurecimiento del casquete",
    "Plastic Volumetric Strain": "Deformación plástica volumétrica",
    "Cap Pressure pc": "Presión del casquete pc",
    # NorSand
    "M_TC - Critical Friction Ratio": "M_TC - Relación de rozamiento crítica",
    "Lambda - Slope of CSL (natural log)": "Lambda - Pendiente de la CSL (logaritmo natural)",
    "H0 - Plastic Hardening Modulus": "H0 - Módulo de endurecimiento plástico",
    "Chi_TC - Dilation Coefficient": "Chi_TC - Coeficiente de dilatancia",
    "N - Volumetric Coupling Coefficient": "N - Coeficiente de acoplamiento volumétrico",
    "Hy - Change in Hardening Modulus": "Hy - Variación del módulo de endurecimiento",
    "Psi0 - Initial State Parameter": "Psi0 - Parámetro de estado inicial",
    "Gamma - Altitude of CSL at 1 kPa": "Gamma - Ordenada de la CSL a 1 kPa",
    "Initial Consolidation Condition": "Condición de consolidación inicial",
    "Cap Softening": "Ablandamiento del casquete",
    "Fluid Bulk Modulus": "Módulo volumétrico del fluido",
    # Power Curve
    "a Parameter": "Parámetro a",
    "b Parameter": "Parámetro b",
    "c Parameter": "Parámetro c",
    "d Parameter": "Parámetro d",
    "Waviness": "Ondulación",
    "Residual a Parameter": "Parámetro a residual",
    "Residual b Parameter": "Parámetro b residual",
    "Residual c Parameter": "Parámetro c residual",
    "Residual d Parameter": "Parámetro d residual",
    "Residual Waviness": "Ondulación residual",
    "Dilation Ratio": "Relación de dilatancia",
    # Barton-Bandis
    "Residual Strength": "Resistencia residual",
    # rock mass modulus methods (spec 022)
    "Generalized Hoek & Diederichs (2006)": "Hoek & Diederichs generalizado (2006)",
    "Simplified Hoek & Diederichs (2006)": "Hoek & Diederichs simplificado (2006)",
    # ---------------------------------------------- failure states / tests
    "Triaxial Test": "Ensayo triaxial",
    "Direct Shear Test": "Ensayo de corte directo",
    "General Test": "Ensayo general",
    "Uniaxial Test": "Ensayo de compresión simple",
    "Biaxial Test": "Ensayo biaxial",
    "Simple Shear Test": "Ensayo de corte simple",
    "Drained": "Drenado",
    "Undrained": "No drenado",
    "Volumetric": "Volumétrica",
    "Compression": "Compresión",
    "Tension": "Tracción",
    # stiffness (spec 013)
    "Linear Isotropic": "Lineal isótropo",
    "Constant Poisson Ratio": "Coeficiente de Poisson constante",
    "Constant Shear Modulus": "Módulo de corte constante",
    # ----------------------------------------------------------- calibration
    "Linear Regression": "Regresión lineal",
    "Absolute": "Absoluto",
    "Relative": "Relativo",
    "Lab Data": "Datos de laboratorio",
    "Rock Mass Data": "Datos del macizo rocoso",
    # ---------------------------------------------------------- point symbols
    "Circle": "Círculo",
    "Square": "Cuadrado",
    "Triangle": "Triángulo",
    "Diamond": "Rombo",
    "Inverted triangle": "Triángulo invertido",
    # -------------------------------------------------------- report sections
    "Cover Page": "Portada",
    "Table of Contents": "Índice",
    "Title": "Título",
    "Project Summary": "Resumen del proyecto",
    "Project Settings": "Configuración del proyecto",
    "Graph Views": "Vistas de gráfica",
    "Samples": "Muestreos",
    "Defined Material Models": "Modelos de material definidos",
    "Defined Failure States": "Estados de rotura definidos",
    "Defined Test Simulations": "Simulaciones de ensayo definidas",
    "Defined Stress Paths": "Trayectorias de tensiones definidas",
    # spec 028: Generalized Hoek-Brown defined by mb, s and a (core.hoek_brown, core.report)
    "mb must be greater than 0.": "mb debe ser mayor que 0.",
    "s must be between 0 and 1.": "s debe estar entre 0 y 1.",
    "a must be between 0.5 and 0.6665, its range for GSI from 100 to 0 (Hoek et al. 2002, eq. 5).":
        "a debe estar entre 0,5 y 0,6665, su intervalo para GSI de 100 a 0 (Hoek et al. 2002, ec. 5).",
    "Computed from GSI, mi and D while Define by is GSI.": "Se calcula con GSI, mi y D mientras «Definir por» sea GSI.",
    "Computed by the Erm method while Define by is GSI.": "Lo calcula el método de Erm mientras «Definir por» sea GSI.",
    "Not used while Define by is mb, s, a.": "No se usa mientras «Definir por» sea mb, s, a.",
    "Not used while Define by is mb, s, a: the Erm methods need GSI and D; give Erm by hand.":
        "No se usa mientras «Definir por» sea mb, s, a: los métodos de Erm necesitan GSI y D; escriba Erm a mano.",
    "With a = 0.5 the GSI is 100 and D cannot be deduced from s.": "Con a = 0,5 el GSI es 100 y D no se puede deducir de s.",
    "With s = 0 no GSI gives these values.": "Con s = 0 ningún GSI da estos valores.",
    "With s = 1 and a above 0.5 no D between 0 and 1 gives these values.":
        "Con s = 1 y a mayor que 0,5 ningún D entre 0 y 1 da estos valores.",
    "The equivalent GSI would be below 1.": "El GSI equivalente sería menor que 1.",
    "The equivalent D would be outside 0 to 1.": "El D equivalente quedaría fuera de 0 a 1.",
    # spec 032: why a material has no Mohr-Coulomb fit (core.material_results.NO_FIT_REASONS)
    "No Mohr-Coulomb fit for this criterion: only Hoek-Brown, Generalized Hoek-Brown, Power Curve and "
    "Barton-Bandis have one.": (
        "Este criterio no tiene ajuste de Mohr-Coulomb: solo lo tienen Hoek-Brown, Hoek-Brown generalizado, Curva "
        "potencial y Barton-Bandis."
    ),
    "No Mohr-Coulomb fit: correct the values marked in the parameters.":
        "Sin ajuste de Mohr-Coulomb: corrija los valores señalados en los parámetros.",
    "No Mohr-Coulomb fit: these parameters give no envelope.":
        "Sin ajuste de Mohr-Coulomb: estos parámetros no dan envolvente.",
    # spec 030: ranges of sigci, GSI, mi and D (core.hoek_brown.INPUT_REASONS)
    "sigci must be greater than 0.": "σci debe ser mayor que 0.",
    "GSI must be between 1 and 100.": "GSI debe estar entre 1 y 100.",
    "mi must be greater than 0.": "mi debe ser mayor que 0.",
    "D must be between 0 and 1.": "D debe estar entre 0 y 1.",
    # spec 033: the blocks of parameters of the sidebar (glossary of spec 024)
    "Classification": "Clasificación",
    "Criterion constants": "Constantes del criterio",
    "Deformability": "Deformabilidad",
    "Peak": "Pico",
    "Critical state": "Estado crítico",
    "Plasticity": "Plasticidad",
    "Initial state": "Estado inicial",
    "Cone": "Cono",
    "Cap": "Casquete",
    "Other": "Otros",
}
