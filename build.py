"""Builds index.html from content.html, figures.py and model.py."""
import pathlib, re
import figures as F, model as m
HERE = pathlib.Path(__file__).parent
REFS = {
 'ppac': ('Petroleum Planning & Analysis Cell. Snapshot of India’s Oil & Gas data, Monthly Ready Reckoner, October 2026. Active domestic LPG customers as on 1 November 2026.', 'https://ppac.gov.in/download.php?file=rep_studies%2F1795591196_1795087072_Final_Snapshot_of_Indias_Oil_Gas_data_Oct_2026_V2_A5+%281%29.pdf', 1),
 'nrl': ('Numaligarh Refinery Limited. Liquefied Petroleum Gas: properties and specifications.', 'https://www.nrl.co.in/upload/nrlLPG-Specifications.pdf', 1),
 'factly': ('Factly. Maharashtra, UP, Tamil Nadu, Bihar and Rajasthan account for half of LPG accidents in last few years.', 'https://factly.in/data-maharashtra-up-tamil-nadu-bihar-and-rajasthan-account-for-half-of-lpg-accidents-in-last-few-years/', 1),
 'cca': ('Clean Cooking Alliance. LPG safety, innovation and market growth.', 'https://cleancooking.org/wp-content/uploads/2021/07/586-1.pdf', 0),
 'cain': ('Smell of Danger: An Analysis of LP-Gas Odorization. American Industrial Hygiene Association Journal, 46(3), 1985, and related work on smell loss with age.', 'https://www.tandfonline.com/doi/abs/10.1080/15298668591394527', 0),
 'ray': ('Ray Energy. LP-gas odorization safety information sheet.', 'https://www.rayenergy.com/uploads/propane-safety-data/1456874057_LP-gas-odorization-safety-info-sheet-ray-energy.pdf', 0),
 'fade': ('US Patent 4,701,303. Odor-fading prevention from organosulfur-odorized liquefied petroleum gas.', 'https://patents.google.com/patent/US4701303A/en', 0),
 'navkar': ('Navkar Systems. LPG gas leak detector guide (seller’s listing).', 'https://navkarsys.com/blogs/guides/lpg-gas-leak-detector-guide', 0),
 'nasa': ('NASA Spinoff 2016. Hydrogen Detection Tape Saves Time and Lives.', 'https://spinoff.nasa.gov/Spinoff2016/ps_5.html', 1),
 'doe': ('US Department of Energy, Fuel Cell Technologies Office. DetecTape: visual leak detectors for hydrogen (webinar slides, 14 March 2016).', 'https://www.energy.gov/sites/prod/files/2016/03/f30/fcto_webinarslides_detectape_h2_leaks_031416.pdf', 1),
 'kr': ('Korean patent publication KR20030073464A. Adhesive tape for detecting leak gas.', 'https://patents.google.com/patent/KR20030073464A/en', 0),
 'gastec': ('Airgas. Gastec ethyl mercaptan detector tube, product page.', 'https://www.airgas.com/product/Safety-Products/Monitors-%26-Calibration-Equipment/Sampling-Tubes-%26-Pumps/p/STD72', 0),
 'is4576': ('Bureau of Indian Standards. IS 4576:1999, Liquefied Petroleum Gases: Specification. Later revised in 2021.', 'https://law.resource.org/pub/in/bis/S11/is.4576.1999.pdf', 1),
 'us': ('US Patent 9,581,574 B2. Method and device for detecting odorants in hydrocarbon gases, with other published ratios.', 'https://patents.google.com/patent/US9581574B2', 0),
 'hpcl': ('Hindustan Petroleum. HP Gas LPG Citizen/Client Charter.', 'https://www.hindustanpetroleum.com/documents/pdf/HP_GAS_LPG_Citizen_Client_Charter.pdf', 0),
 'toi': ('The Times of India, 13 October 2026. Class 9 student wins $9,500 int’l grant to develop gas leak detection tape.', 'https://timesofindia.indiatimes.com/city/ranchi/class-9-student-wins-9500-intl-grant-to-develop-gas-leak-detection-tape/articleshow/134918647.cms', 1),
 'avenue': ('Avenue Mail. Jamshedpur student’s LPG safety idea earns INSPIRE MANAK Award.', 'https://avenuemail.in/jamshedpur-students-lpg-safety-idea-earns-inspire-manak-award/', 1),
 'kk': ('Kan and Krishme. Grace period in Indian patent law.', 'https://kankrishme.com/grace-period-in-indian-patent-law/', 0),
 'amazon': ('Amazon.in. LPG gas regulator listings (outlet pressure of 300 mm water).', 'https://www.amazon.in/lpg-gas-regulator/s?k=lpg+gas+regulator', 0)}


def numbers():
    q, pc = m.leak_low, lambda v: f'{100 * v:.0f}%'
    h = m.HOMES / 1e5
    return dict(homes=f'{m.HOMES / 1e7:.1f}', q05=f'{q(.5):.0f}', q05h=f'{m.leak_high(.5):.0f}', ratio=f'{m.leak_high(1) / q(1):.0f}',
        od1=f'{m.odorant_vapour(1):.0f}', od10=f'{m.odorant_vapour(.1):.0f}', ppv1=pc(m.ppv(.001, .95, .01)), ppv01=pc(m.ppv(.001, .95, .0001)),
        perm=f'{1869 / 3.5 / m.HOMES * 1e6:.1f}', mm=f'{m.M_LPG:.1f}', rho=f'{m.RHO:.2f}', rel=f'{m.REL_DENSITY:.2f}',
        t40=f'{m.hours_to(1.8, 40, 2.25, .5):.1f}', t80=f'{m.hours_to(1.8, 80, 2.25, .5):.1f}', load=f'{m.visible_load():.0f}',
        s10=f'{60 * m.signal_hours(10):.0f}', s1=f'{m.signal_hours(10, capture=.01):.0f}', n001=f'{m.trials_needed(.001):,}',
        h01=f'{h * .001:.1f}', h1=f'{h * .01:.1f}', h10=f'{h * .1 / 100:.2f}', t01=f'{h * .003:.1f}', t1=f'{h * .03:.0f}', t10=f'{h * .3 / 100:.1f}',
        r01=f'{m.revenue_crore(.001, 3):.1f}', r1=f'{m.revenue_crore(.01, 3):.0f}', r10=f'{m.revenue_crore(.1, 3):.0f}')


def render():
    s, vals, order, n = (HERE / 'content.html').read_text(), numbers(), [], [0]
    s = re.sub(r'\{\{(\w+)\}\}', lambda k: vals[k[1]], s)
    def fig(k):
        n[0] += 1
        name = k[1]
        return f'<figure id="fig{n[0]}"><div class="scroll">{getattr(F, name)().replace(chr(34) + "ar" + chr(34), chr(34) + "ar" + str(n[0]) + chr(34)).replace("url(#ar)", f"url(#ar{n[0]})")}</div><figcaption><b>Figure {n[0]}.</b> {k[2]}</figcaption></figure>'
    s = re.sub(r'\{\{fig:(\w+)\|(.*?)\}\}', fig, s, flags=re.S)
    def ref(k):
        if k[1] not in order: order.append(k[1])
        i = order.index(k[1]) + 1
        return f'<a class="ref" href="#r{i}">[{i}]</a>'
    s = re.sub(r'\[\[(\w+)\]\]', ref, s)
    assert set(order) == set(REFS), set(REFS) - set(order)
    s += '<section id="refs"><h2>References</h2><p class="small">† Read only in summary while preparing this version. Check the full document before quoting.</p><ol class="refs">' + ''.join(
        f'<li id="r{i}">{REFS[k][0].replace("&", "&amp;")} <a href="{REFS[k][1].replace("&", "&amp;")}">Link</a>{"" if REFS[k][2] else " †"}</li>' for i, k in enumerate(order, 1)) + '</ol></section>'
    toc = ''.join(f'<li><a href="#{a}">{b}</a></li>' for a, b in re.findall(r'<section id="(\w+)"[^>]*><h2>(.*?)</h2>', s))
    return (HERE / 'template.html').read_text().replace('<!--TOC-->', toc).replace('<!--BODY-->', s)


if __name__ == '__main__':
    (HERE / 'index.html').write_text(render()); print('index.html built')
