import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

poll_effect = """
    useEffect(() => {
        let interval;
        if (view === 'detail' && currentIncident) {
            if (['OPEN', 'ANALYZING', 'RECOVERING'].includes(currentIncident.status)) {
                interval = setInterval(() => {
                    handleViewIncident(currentIncident.id, false);
                }, 3000);
            }
        }
        return () => {
            if (interval) clearInterval(interval);
        };
    }, [view, currentIncident?.status]);
"""

if "interval = setInterval" not in content:
    # We need to change handleViewIncident to take a second param to avoid resetting loading
    content = content.replace(
        "const handleViewIncident = async (id) => {",
        "const handleViewIncident = async (id, showLoading = true) => {"
    )
    content = content.replace(
        "setLoading(true);",
        "if (showLoading) setLoading(true);"
    )
    
    # insert effect after the first effect
    content = content.replace(
        "    }, [view]);",
        "    }, [view]);\n" + poll_effect
    )
    
    with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
        f.write(content)
    print("Successfully patched IncidentsPage.jsx for polling")
else:
    print("Already patched polling")
