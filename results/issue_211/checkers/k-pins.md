# The nine pins of (K), copied verbatim from results/issue_205/brief.md:33-41

    - (e) `reject`: `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`
    - (e) everything else: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - K4 `skip`/`keep`/`omitted`: `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - K4 `reject` (G1's step-3 outcome): `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`
    - K4 orphaned under `Offer = other`: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`
    - K4 a different entry: `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - K4 reapproval (match): `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - K4 a create with `m`: `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - K4 reapproval (create): `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
